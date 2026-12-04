from datetime import datetime
from flask import Blueprint, abort, flash, redirect, render_template, request, send_file, url_for
from flask_login import current_user, login_required
from sqlalchemy import or_

from extensions import db
from models import Application, Internship, Job, RecruiterProfile
from utils import (
    JOB_CATEGORIES,
    is_safe_http_url,
    is_valid_email,
    resolve_resume_path,
    role_required,
)

recruiter_bp = Blueprint("recruiter", __name__)


def _get_recruiter_profile() -> RecruiterProfile:
    profile = current_user.recruiter_profile
    if not profile:
        abort(403)
    return profile


def _recruiter_owns_application(profile: RecruiterProfile, application: Application) -> bool:
    if application.job and application.job.recruiter_id == profile.id:
        return True
    if application.internship and application.internship.recruiter_id == profile.id:
        return True
    return False


def _parse_date(date_str: str):
    if not date_str:
        return None, None
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").date(), None
    except ValueError:
        return None, "Deadline must be a valid YYYY-MM-DD date."


@recruiter_bp.route("/dashboard")
@login_required
@role_required("recruiter")
def dashboard():
    profile = _get_recruiter_profile()
    jobs = Job.query.filter_by(recruiter_id=profile.id).all()
    internships = Internship.query.filter_by(recruiter_id=profile.id).all()

    job_ids = [j.id for j in jobs]
    internship_ids = [i.id for i in internships]

    apps_query = Application.query.filter(
        or_(
            Application.job_id.in_(job_ids) if job_ids else False,
            Application.internship_id.in_(internship_ids) if internship_ids else False,
        )
    )
    all_apps = apps_query.order_by(Application.applied_at.desc()).all()

    metrics = {
        "active_jobs": sum(1 for j in jobs if j.status == "active"),
        "active_internships": sum(1 for i in internships if i.status == "active"),
        "total_applications": len(all_apps),
        "shortlisted": sum(1 for a in all_apps if a.application_status == "Shortlisted"),
        "selected": sum(1 for a in all_apps if a.application_status == "Selected"),
    }

    return render_template(
        "recruiter/dashboard.html",
        profile=profile,
        company=profile.company,
        metrics=metrics,
        recent_applications=all_apps[:8],
    )


@recruiter_bp.route("/company", methods=["GET", "POST"])
@login_required
@role_required("recruiter")
def company_profile():
    profile = _get_recruiter_profile()
    company = profile.company

    if request.method == "POST":
        company_name = request.form.get("company_name", "").strip()
        location = request.form.get("location", "").strip()
        website = request.form.get("website", "").strip()
        contact_email = request.form.get("contact_email", "").strip()
        description = request.form.get("description", "").strip()
        designation = request.form.get("designation", "").strip()

        errors = []
        if len(company_name) < 2:
            errors.append("Company name is required.")
        if not is_safe_http_url(website):
            errors.append("Website must begin with http:// or https://.")
        if contact_email and not is_valid_email(contact_email):
            errors.append("Please enter a valid contact email.")

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template(
                "recruiter/company_profile.html", profile=profile, company=company
            )

        company.company_name = company_name
        company.location = location or None
        company.website = website or None
        company.contact_email = contact_email or None
        company.description = description or None
        profile.designation = designation or None

        db.session.commit()
        flash("Company profile updated.", "success")
        return redirect(url_for("recruiter.company_profile"))

    return render_template("recruiter/company_profile.html", profile=profile, company=company)


@recruiter_bp.route("/jobs")
@login_required
@role_required("recruiter")
def manage_jobs():
    profile = _get_recruiter_profile()
    status_filter = request.args.get("status", "").strip()
    query = Job.query.filter_by(recruiter_id=profile.id)
    if status_filter in {"active", "closed"}:
        query = query.filter_by(status=status_filter)

    jobs = query.order_by(Job.created_at.desc()).all()
    return render_template(
        "recruiter/manage_jobs.html", jobs=jobs, status_filter=status_filter
    )


@recruiter_bp.route("/jobs/new", methods=["GET", "POST"])
@login_required
@role_required("recruiter")
def create_job():
    profile = _get_recruiter_profile()

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "Software Development").strip()
        description = request.form.get("description", "").strip()
        responsibilities = request.form.get("responsibilities", "").strip()
        qualifications = request.form.get("qualifications", "").strip()
        skills = request.form.get("skills", "").strip()
        location = request.form.get("location", "").strip()
        employment_type = request.form.get("employment_type", "Full-time").strip()
        salary = request.form.get("salary", "").strip()
        experience = request.form.get("experience", "0-2 Years").strip()
        deadline_raw = request.form.get("deadline", "").strip()
        status = request.form.get("status", "active").strip()

        errors = []
        if len(title) < 3:
            errors.append("Job title must be at least 3 characters.")
        if len(description) < 15:
            errors.append("Job description must be at least 15 characters.")
        if not responsibilities:
            errors.append("Please list key responsibilities.")
        if not qualifications:
            errors.append("Please specify required qualifications.")
        if not skills:
            errors.append("Please list required skills.")
        if not location:
            errors.append("Location is required.")
        if status not in {"active", "closed"}:
            status = "active"

        deadline, date_err = _parse_date(deadline_raw)
        if date_err:
            errors.append(date_err)

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template(
                "recruiter/job_form.html",
                job=None,
                form_data=request.form,
                categories=JOB_CATEGORIES,
            )

        job = Job(
            recruiter_id=profile.id,
            company_id=profile.company_id,
            title=title,
            category=category,
            description=description,
            responsibilities=responsibilities,
            qualifications=qualifications,
            skills=skills,
            location=location,
            employment_type=employment_type,
            salary=salary or None,
            experience=experience or "0-2 Years",
            deadline=deadline,
            status=status,
            is_demo=False,
        )
        db.session.add(job)
        db.session.commit()
        flash(f"Job posting '{job.title}' created.", "success")
        return redirect(url_for("recruiter.manage_jobs"))

    return render_template(
        "recruiter/job_form.html", job=None, form_data={}, categories=JOB_CATEGORIES
    )


@recruiter_bp.route("/jobs/<int:job_id>/edit", methods=["GET", "POST"])
@login_required
@role_required("recruiter")
def edit_job(job_id: int):
    profile = _get_recruiter_profile()
    job = db.get_or_404(Job, job_id)
    if job.recruiter_id != profile.id:
        abort(403)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "Software Development").strip()
        description = request.form.get("description", "").strip()
        responsibilities = request.form.get("responsibilities", "").strip()
        qualifications = request.form.get("qualifications", "").strip()
        skills = request.form.get("skills", "").strip()
        location = request.form.get("location", "").strip()
        employment_type = request.form.get("employment_type", "Full-time").strip()
        salary = request.form.get("salary", "").strip()
        experience = request.form.get("experience", "0-2 Years").strip()
        deadline_raw = request.form.get("deadline", "").strip()
        status = request.form.get("status", "active").strip()

        errors = []
        if len(title) < 3:
            errors.append("Job title must be at least 3 characters.")
        if len(description) < 15:
            errors.append("Job description must be at least 15 characters.")
        if not responsibilities or not qualifications or not skills or not location:
            errors.append("Responsibilities, qualifications, skills, and location are required.")

        deadline, date_err = _parse_date(deadline_raw)
        if date_err:
            errors.append(date_err)

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template(
                "recruiter/job_form.html",
                job=job,
                form_data=request.form,
                categories=JOB_CATEGORIES,
            )

        job.title = title
        job.category = category
        job.description = description
        job.responsibilities = responsibilities
        job.qualifications = qualifications
        job.skills = skills
        job.location = location
        job.employment_type = employment_type
        job.salary = salary or None
        job.experience = experience or "0-2 Years"
        job.deadline = deadline
        job.status = status if status in {"active", "closed"} else "active"

        db.session.commit()
        flash(f"Updated job posting '{job.title}'.", "success")
        return redirect(url_for("recruiter.manage_jobs"))

    return render_template(
        "recruiter/job_form.html", job=job, form_data={}, categories=JOB_CATEGORIES
    )


@recruiter_bp.route("/jobs/<int:job_id>/toggle", methods=["POST"])
@login_required
@role_required("recruiter")
def toggle_job_status(job_id: int):
    profile = _get_recruiter_profile()
    job = db.get_or_404(Job, job_id)
    if job.recruiter_id != profile.id:
        abort(403)
    job.status = "closed" if job.status == "active" else "active"
    db.session.commit()
    flash(f"Job '{job.title}' marked as {job.status}.", "info")
    return redirect(url_for("recruiter.manage_jobs"))


@recruiter_bp.route("/jobs/<int:job_id>/delete", methods=["POST"])
@login_required
@role_required("recruiter")
def delete_job(job_id: int):
    profile = _get_recruiter_profile()
    job = db.get_or_404(Job, job_id)
    if job.recruiter_id != profile.id:
        abort(403)
    title = job.title
    db.session.delete(job)
    db.session.commit()
    flash(f"Deleted job posting '{title}'.", "info")
    return redirect(url_for("recruiter.manage_jobs"))


@recruiter_bp.route("/internships")
@login_required
@role_required("recruiter")
def manage_internships():
    profile = _get_recruiter_profile()
    status_filter = request.args.get("status", "").strip()
    query = Internship.query.filter_by(recruiter_id=profile.id)
    if status_filter in {"active", "closed"}:
        query = query.filter_by(status=status_filter)

    internships = query.order_by(Internship.created_at.desc()).all()
    return render_template(
        "recruiter/manage_internships.html",
        internships=internships,
        status_filter=status_filter,
    )


@recruiter_bp.route("/internships/new", methods=["GET", "POST"])
@login_required
@role_required("recruiter")
def create_internship():
    profile = _get_recruiter_profile()

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "Web Development").strip()
        description = request.form.get("description", "").strip()
        responsibilities = request.form.get("responsibilities", "").strip()
        skills = request.form.get("skills", "").strip()
        location = request.form.get("location", "").strip()
        duration = request.form.get("duration", "").strip()
        stipend = request.form.get("stipend", "").strip()
        work_mode = request.form.get("work_mode", "Onsite").strip()
        eligibility = request.form.get("eligibility", "").strip()
        deadline_raw = request.form.get("deadline", "").strip()
        status = request.form.get("status", "active").strip()

        errors = []
        if len(title) < 3:
            errors.append("Internship title must be at least 3 characters.")
        if len(description) < 15:
            errors.append("Description must be at least 15 characters.")
        if not responsibilities or not skills or not location or not duration or not eligibility:
            errors.append(
                "Responsibilities, skills, location, duration, and eligibility are required."
            )
        if work_mode not in {"Remote", "Onsite", "Hybrid"}:
            work_mode = "Onsite"
        if status not in {"active", "closed"}:
            status = "active"

        deadline, date_err = _parse_date(deadline_raw)
        if date_err:
            errors.append(date_err)

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template(
                "recruiter/internship_form.html",
                internship=None,
                form_data=request.form,
                categories=JOB_CATEGORIES,
            )

        internship = Internship(
            recruiter_id=profile.id,
            company_id=profile.company_id,
            title=title,
            category=category,
            description=description,
            responsibilities=responsibilities,
            skills=skills,
            location=location,
            duration=duration,
            stipend=stipend or None,
            work_mode=work_mode,
            eligibility=eligibility,
            deadline=deadline,
            status=status,
            is_demo=False,
        )
        db.session.add(internship)
        db.session.commit()
        flash(f"Internship '{internship.title}' published.", "success")
        return redirect(url_for("recruiter.manage_internships"))

    return render_template(
        "recruiter/internship_form.html",
        internship=None,
        form_data={},
        categories=JOB_CATEGORIES,
    )


@recruiter_bp.route("/internships/<int:internship_id>/edit", methods=["GET", "POST"])
@login_required
@role_required("recruiter")
def edit_internship(internship_id: int):
    profile = _get_recruiter_profile()
    internship = db.get_or_404(Internship, internship_id)
    if internship.recruiter_id != profile.id:
        abort(403)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "Web Development").strip()
        description = request.form.get("description", "").strip()
        responsibilities = request.form.get("responsibilities", "").strip()
        skills = request.form.get("skills", "").strip()
        location = request.form.get("location", "").strip()
        duration = request.form.get("duration", "").strip()
        stipend = request.form.get("stipend", "").strip()
        work_mode = request.form.get("work_mode", "Onsite").strip()
        eligibility = request.form.get("eligibility", "").strip()
        deadline_raw = request.form.get("deadline", "").strip()
        status = request.form.get("status", "active").strip()

        errors = []
        if len(title) < 3:
            errors.append("Internship title must be at least 3 characters.")
        if len(description) < 15:
            errors.append("Description must be at least 15 characters.")
        if not responsibilities or not skills or not location or not duration or not eligibility:
            errors.append(
                "Responsibilities, skills, location, duration, and eligibility are required."
            )

        deadline, date_err = _parse_date(deadline_raw)
        if date_err:
            errors.append(date_err)

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template(
                "recruiter/internship_form.html",
                internship=internship,
                form_data=request.form,
                categories=JOB_CATEGORIES,
            )

        internship.title = title
        internship.category = category
        internship.description = description
        internship.responsibilities = responsibilities
        internship.skills = skills
        internship.location = location
        internship.duration = duration
        internship.stipend = stipend or None
        internship.work_mode = work_mode if work_mode in {"Remote", "Onsite", "Hybrid"} else "Onsite"
        internship.eligibility = eligibility
        internship.deadline = deadline
        internship.status = status if status in {"active", "closed"} else "active"

        db.session.commit()
        flash(f"Updated internship '{internship.title}'.", "success")
        return redirect(url_for("recruiter.manage_internships"))

    return render_template(
        "recruiter/internship_form.html",
        internship=internship,
        form_data={},
        categories=JOB_CATEGORIES,
    )


@recruiter_bp.route("/internships/<int:internship_id>/toggle", methods=["POST"])
@login_required
@role_required("recruiter")
def toggle_internship_status(internship_id: int):
    profile = _get_recruiter_profile()
    internship = db.get_or_404(Internship, internship_id)
    if internship.recruiter_id != profile.id:
        abort(403)
    internship.status = "closed" if internship.status == "active" else "active"
    db.session.commit()
    flash(f"Internship '{internship.title}' marked as {internship.status}.", "info")
    return redirect(url_for("recruiter.manage_internships"))


@recruiter_bp.route("/internships/<int:internship_id>/delete", methods=["POST"])
@login_required
@role_required("recruiter")
def delete_internship(internship_id: int):
    profile = _get_recruiter_profile()
    internship = db.get_or_404(Internship, internship_id)
    if internship.recruiter_id != profile.id:
        abort(403)
    title = internship.title
    db.session.delete(internship)
    db.session.commit()
    flash(f"Deleted internship '{title}'.", "info")
    return redirect(url_for("recruiter.manage_internships"))


@recruiter_bp.route("/applicants")
@login_required
@role_required("recruiter")
def applicants():
    profile = _get_recruiter_profile()
    own_jobs = Job.query.filter_by(recruiter_id=profile.id).all()
    own_internships = Internship.query.filter_by(recruiter_id=profile.id).all()
    job_ids = [j.id for j in own_jobs]
    internship_ids = [i.id for i in own_internships]

    target_filter = request.args.get("listing", "").strip()
    status_filter = request.args.get("status", "").strip()

    query = Application.query.filter(
        or_(
            Application.job_id.in_(job_ids) if job_ids else False,
            Application.internship_id.in_(internship_ids) if internship_ids else False,
        )
    )

    if target_filter.startswith("job_"):
        try:
            jid = int(target_filter.split("_", 1)[1])
            if jid in job_ids:
                query = query.filter(Application.job_id == jid)
        except ValueError:
            pass
    elif target_filter.startswith("internship_"):
        try:
            iid = int(target_filter.split("_", 1)[1])
            if iid in internship_ids:
                query = query.filter(Application.internship_id == iid)
        except ValueError:
            pass

    if status_filter in Application.VALID_STATUSES:
        query = query.filter(Application.application_status == status_filter)

    applications = query.order_by(Application.applied_at.desc()).all()
    return render_template(
        "recruiter/applicants.html",
        applications=applications,
        own_jobs=own_jobs,
        own_internships=own_internships,
        target_filter=target_filter,
        status_filter=status_filter,
        valid_statuses=Application.VALID_STATUSES,
    )


@recruiter_bp.route("/applicants/<int:app_id>", methods=["GET", "POST"])
@login_required
@role_required("recruiter")
def applicant_detail(app_id: int):
    profile = _get_recruiter_profile()
    application = db.get_or_404(Application, app_id)
    if not _recruiter_owns_application(profile, application):
        abort(403)

    if request.method == "POST":
        new_status = request.form.get("application_status", "").strip()
        notes = request.form.get("recruiter_notes", "").strip()

        if new_status not in Application.VALID_STATUSES:
            flash("Invalid application status selected.", "danger")
        else:
            application.application_status = new_status
            application.recruiter_notes = notes or None
            db.session.commit()
            flash(f"Application status updated to '{new_status}'.", "success")
            return redirect(url_for("recruiter.applicant_detail", app_id=application.id))

    return render_template(
        "recruiter/applicant_detail.html",
        application=application,
        valid_statuses=Application.VALID_STATUSES,
    )


@recruiter_bp.route("/applicants/<int:app_id>/resume")
@login_required
@role_required("recruiter")
def download_applicant_resume(app_id: int):
    profile = _get_recruiter_profile()
    application = db.get_or_404(Application, app_id)
    if not _recruiter_owns_application(profile, application):
        abort(403)

    file_path = resolve_resume_path(application.resume_path)
    if not file_path:
        flash("Applicant resume file could not be found.", "warning")
        return redirect(url_for("recruiter.applicant_detail", app_id=app_id))

    return send_file(file_path, as_attachment=False, mimetype="application/pdf")
