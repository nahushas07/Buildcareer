from flask import Blueprint, flash, redirect, render_template, request, send_file, url_for
from flask_login import current_user, login_required
from sqlalchemy.exc import IntegrityError

from extensions import db
from models import Application, Internship, Job, StudentProfile
from utils import resolve_resume_path, role_required, save_resume_pdf

student_bp = Blueprint("student", __name__)


def _get_student_profile() -> StudentProfile:
    profile = current_user.student_profile
    if not profile:
        profile = StudentProfile(user_id=current_user.id)
        db.session.add(profile)
        db.session.commit()
    return profile


@student_bp.route("/dashboard")
@login_required
@role_required("student")
def dashboard():
    profile = _get_student_profile()
    applications = Application.query.filter_by(student_id=profile.id).order_by(
        Application.applied_at.desc()
    )
    all_apps = applications.all()

    status_counts = {
        "total": len(all_apps),
        "pending": sum(1 for a in all_apps if a.application_status in {"Pending", "Under Review"}),
        "shortlisted": sum(1 for a in all_apps if a.application_status == "Shortlisted"),
        "selected": sum(1 for a in all_apps if a.application_status == "Selected"),
    }

    profile_fields = [
        current_user.full_name,
        current_user.phone,
        profile.college,
        profile.degree,
        profile.branch,
        profile.graduation_year,
        profile.skills,
        profile.resume_path,
    ]
    completion_pct = int((sum(1 for f in profile_fields if f) / len(profile_fields)) * 100)

    return render_template(
        "student/dashboard.html",
        profile=profile,
        recent_applications=all_apps[:5],
        status_counts=status_counts,
        completion_pct=completion_pct,
    )


@student_bp.route("/profile")
@login_required
@role_required("student")
def profile():
    student_profile = _get_student_profile()
    return render_template("student/profile.html", profile=student_profile)


@student_bp.route("/profile/edit", methods=["GET", "POST"])
@login_required
@role_required("student")
def edit_profile():
    student_profile = _get_student_profile()

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        phone = request.form.get("phone", "").strip()
        college = request.form.get("college", "").strip()
        degree = request.form.get("degree", "").strip()
        branch = request.form.get("branch", "").strip()
        grad_year_raw = request.form.get("graduation_year", "").strip()
        skills = request.form.get("skills", "").strip()
        profile_summary = request.form.get("profile_summary", "").strip()

        errors = []
        if len(full_name) < 2:
            errors.append("Full name must be at least 2 characters.")

        grad_year = None
        if grad_year_raw:
            try:
                grad_year = int(grad_year_raw)
                if grad_year < 1990 or grad_year > 2035:
                    errors.append("Graduation year must be between 1990 and 2035.")
            except ValueError:
                errors.append("Graduation year must be a valid number.")

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template("student/edit_profile.html", profile=student_profile)

        current_user.full_name = full_name
        current_user.phone = phone or None
        student_profile.college = college or None
        student_profile.degree = degree or None
        student_profile.branch = branch or None
        student_profile.graduation_year = grad_year
        student_profile.skills = skills or None
        student_profile.profile_summary = profile_summary or None

        db.session.commit()
        flash("Your profile has been updated.", "success")
        return redirect(url_for("student.profile"))

    return render_template("student/edit_profile.html", profile=student_profile)


@student_bp.route("/resume", methods=["GET", "POST"])
@login_required
@role_required("student")
def resume():
    student_profile = _get_student_profile()

    if request.method == "POST":
        file_obj = request.files.get("resume")
        saved_name, err = save_resume_pdf(file_obj)
        if err:
            flash(err, "danger")
            return render_template("student/resume.html", profile=student_profile)

        student_profile.resume_path = saved_name
        db.session.commit()
        flash("Resume uploaded and saved to your profile.", "success")
        return redirect(url_for("student.resume"))

    return render_template("student/resume.html", profile=student_profile)


@student_bp.route("/resume/download")
@login_required
@role_required("student")
def download_own_resume():
    student_profile = _get_student_profile()
    file_path = resolve_resume_path(student_profile.resume_path)
    if not file_path:
        flash("No uploaded resume file found.", "warning")
        return redirect(url_for("student.resume"))
    return send_file(file_path, as_attachment=False, mimetype="application/pdf")


@student_bp.route("/jobs")
@login_required
@role_required("student")
def browse_jobs():
    return redirect(url_for("main.jobs", **request.args))


@student_bp.route("/internships")
@login_required
@role_required("student")
def browse_internships():
    return redirect(url_for("main.internships", **request.args))


@student_bp.route("/apply/job/<int:job_id>", methods=["POST"])
@login_required
@role_required("student")
def apply_job(job_id: int):
    student_profile = _get_student_profile()
    job = db.get_or_404(Job, job_id)

    if not job.is_accepting_applications:
        flash("This job posting is closed or past its application deadline.", "warning")
        return redirect(url_for("main.job_detail", job_id=job.id))

    existing = Application.query.filter_by(
        student_id=student_profile.id,
        job_id=job.id,
    ).first()
    if existing:
        flash("You have already applied for this job.", "info")
        return redirect(url_for("student.application_detail", app_id=existing.id))

    resume_choice = request.form.get("resume_choice", "existing")
    cover_letter = request.form.get("cover_letter", "").strip()
    resume_filename = None

    if resume_choice == "upload" or (
        request.files.get("resume") and request.files["resume"].filename
    ):
        saved_name, err = save_resume_pdf(request.files.get("resume"))
        if err:
            flash(err, "danger")
            return redirect(url_for("main.job_detail", job_id=job.id))
        resume_filename = saved_name
        if not student_profile.resume_path:
            student_profile.resume_path = saved_name
    elif student_profile.resume_path and resolve_resume_path(student_profile.resume_path):
        resume_filename = student_profile.resume_path
    else:
        flash("Please upload a PDF resume before submitting your application.", "warning")
        return redirect(url_for("main.job_detail", job_id=job.id))

    application = Application(
        student_id=student_profile.id,
        job_id=job.id,
        internship_id=None,
        resume_path=resume_filename,
        cover_letter=cover_letter or None,
        application_status="Pending",
    )

    try:
        db.session.add(application)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        flash("Duplicate application detected for this job.", "warning")
        return redirect(url_for("main.job_detail", job_id=job.id))

    flash(f"Your application for '{job.title}' has been submitted.", "success")
    return redirect(url_for("student.application_detail", app_id=application.id))


@student_bp.route("/apply/internship/<int:internship_id>", methods=["POST"])
@login_required
@role_required("student")
def apply_internship(internship_id: int):
    student_profile = _get_student_profile()
    internship = db.get_or_404(Internship, internship_id)

    if not internship.is_accepting_applications:
        flash("This internship is closed or past its application deadline.", "warning")
        return redirect(url_for("main.internship_detail", internship_id=internship.id))

    existing = Application.query.filter_by(
        student_id=student_profile.id,
        internship_id=internship.id,
    ).first()
    if existing:
        flash("You have already applied for this internship.", "info")
        return redirect(url_for("student.application_detail", app_id=existing.id))

    resume_choice = request.form.get("resume_choice", "existing")
    cover_letter = request.form.get("cover_letter", "").strip()
    resume_filename = None

    if resume_choice == "upload" or (
        request.files.get("resume") and request.files["resume"].filename
    ):
        saved_name, err = save_resume_pdf(request.files.get("resume"))
        if err:
            flash(err, "danger")
            return redirect(url_for("main.internship_detail", internship_id=internship.id))
        resume_filename = saved_name
        if not student_profile.resume_path:
            student_profile.resume_path = saved_name
    elif student_profile.resume_path and resolve_resume_path(student_profile.resume_path):
        resume_filename = student_profile.resume_path
    else:
        flash("Please upload a PDF resume before submitting your application.", "warning")
        return redirect(url_for("main.internship_detail", internship_id=internship.id))

    application = Application(
        student_id=student_profile.id,
        job_id=None,
        internship_id=internship.id,
        resume_path=resume_filename,
        cover_letter=cover_letter or None,
        application_status="Pending",
    )

    try:
        db.session.add(application)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        flash("Duplicate application detected for this internship.", "warning")
        return redirect(url_for("main.internship_detail", internship_id=internship.id))

    flash(f"Your application for '{internship.title}' has been submitted.", "success")
    return redirect(url_for("student.application_detail", app_id=application.id))


@student_bp.route("/applications")
@login_required
@role_required("student")
def applications():
    student_profile = _get_student_profile()
    type_filter = request.args.get("type", "").strip()
    status_filter = request.args.get("status", "").strip()

    query = Application.query.filter_by(student_id=student_profile.id)
    if type_filter == "job":
        query = query.filter(Application.job_id.isnot(None))
    elif type_filter == "internship":
        query = query.filter(Application.internship_id.isnot(None))

    if status_filter in Application.VALID_STATUSES:
        query = query.filter(Application.application_status == status_filter)

    apps = query.order_by(Application.applied_at.desc()).all()
    return render_template(
        "student/applications.html",
        applications=apps,
        type_filter=type_filter,
        status_filter=status_filter,
        valid_statuses=Application.VALID_STATUSES,
    )


@student_bp.route("/applications/<int:app_id>")
@login_required
@role_required("student")
def application_detail(app_id: int):
    student_profile = _get_student_profile()
    application = db.get_or_404(Application, app_id)
    if application.student_id != student_profile.id:
        flash("You do not have permission to view this application.", "danger")
        return redirect(url_for("student.applications"))

    return render_template("student/application_detail.html", application=application)


@student_bp.route("/applications/<int:app_id>/resume")
@login_required
@role_required("student")
def download_application_resume(app_id: int):
    student_profile = _get_student_profile()
    application = db.get_or_404(Application, app_id)
    if application.student_id != student_profile.id:
        flash("Unauthorized resume access.", "danger")
        return redirect(url_for("student.applications"))

    file_path = resolve_resume_path(application.resume_path)
    if not file_path:
        flash("Resume file is no longer available on disk.", "warning")
        return redirect(url_for("student.application_detail", app_id=app_id))
    return send_file(file_path, as_attachment=False, mimetype="application/pdf")


@student_bp.route("/applications/<int:app_id>/withdraw", methods=["POST"])
@login_required
@role_required("student")
def withdraw_application(app_id: int):
    student_profile = _get_student_profile()
    application = db.get_or_404(Application, app_id)
    if application.student_id != student_profile.id:
        flash("You do not have permission to withdraw this application.", "danger")
        return redirect(url_for("student.applications"))

    if not application.can_withdraw:
        flash(
            "This application can no longer be withdrawn because a hiring decision has already progressed.",
            "warning",
        )
        return redirect(url_for("student.application_detail", app_id=app_id))

    title = application.opportunity.title if application.opportunity else "opportunity"
    db.session.delete(application)
    db.session.commit()
    flash(f"Withdrew your application for '{title}'.", "info")
    return redirect(url_for("student.applications"))
