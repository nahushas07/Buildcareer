from flask import Blueprint, flash, redirect, render_template, request, send_file, url_for
from flask_login import current_user, login_required
from sqlalchemy import or_

from extensions import db
from models import (
    Application,
    Company,
    ContactMessage,
    Internship,
    Job,
    RecruiterProfile,
    User,
)
from utils import resolve_resume_path, role_required

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/dashboard")
@login_required
@role_required("admin")
def dashboard():
    stats = {
        "students": User.query.filter_by(role="student").count(),
        "recruiters": User.query.filter_by(role="recruiter").count(),
        "companies": Company.query.count(),
        "jobs": Job.query.count(),
        "active_jobs": Job.query.filter_by(status="active").count(),
        "internships": Internship.query.count(),
        "active_internships": Internship.query.filter_by(status="active").count(),
        "applications": Application.query.count(),
    }

    recent_users = User.query.order_by(User.created_at.desc()).limit(6).all()
    recent_applications = (
        Application.query.order_by(Application.applied_at.desc()).limit(6).all()
    )
    recent_messages = (
        ContactMessage.query.order_by(ContactMessage.created_at.desc()).limit(5).all()
    )

    return render_template(
        "admin/dashboard.html",
        stats=stats,
        recent_users=recent_users,
        recent_applications=recent_applications,
        recent_messages=recent_messages,
    )


@admin_bp.route("/students")
@login_required
@role_required("admin")
def manage_students():
    q = request.args.get("q", "").strip()
    query = User.query.filter_by(role="student")
    if q:
        pattern = f"%{q}%"
        query = query.filter(
            or_(User.full_name.ilike(pattern), User.email.ilike(pattern))
        )
    students = query.order_by(User.created_at.desc()).all()
    return render_template("admin/students.html", students=students, q=q)


@admin_bp.route("/recruiters")
@login_required
@role_required("admin")
def manage_recruiters():
    q = request.args.get("q", "").strip()
    query = User.query.filter_by(role="recruiter")
    if q:
        pattern = f"%{q}%"
        query = query.filter(
            or_(User.full_name.ilike(pattern), User.email.ilike(pattern))
        )
    recruiters = query.order_by(User.created_at.desc()).all()
    return render_template("admin/recruiters.html", recruiters=recruiters, q=q)


@admin_bp.route("/users/<int:user_id>/toggle-status", methods=["POST"])
@login_required
@role_required("admin")
def toggle_user_status(user_id: int):
    user = db.get_or_404(User, user_id)
    if user.id == current_user.id:
        flash("You cannot deactivate your own administrator account.", "warning")
        return redirect(request.referrer or url_for("admin.dashboard"))

    user.account_status = "inactive" if user.account_status == "active" else "active"
    db.session.commit()
    flash(
        f"Account for {user.full_name} is now {user.account_status}.",
        "info",
    )
    if user.role == "student":
        return redirect(url_for("admin.manage_students"))
    if user.role == "recruiter":
        return redirect(url_for("admin.manage_recruiters"))
    return redirect(url_for("admin.dashboard"))


@admin_bp.route("/companies")
@login_required
@role_required("admin")
def manage_companies():
    q = request.args.get("q", "").strip()
    query = Company.query
    if q:
        pattern = f"%{q}%"
        query = query.filter(
            or_(Company.company_name.ilike(pattern), Company.location.ilike(pattern))
        )
    companies = query.order_by(Company.created_at.desc()).all()
    return render_template("admin/companies.html", companies=companies, q=q)


@admin_bp.route("/companies/<int:company_id>/delete", methods=["POST"])
@login_required
@role_required("admin")
def delete_company(company_id: int):
    company = db.get_or_404(Company, company_id)
    name = company.company_name
    # Also remove recruiter profiles and user accounts tied exclusively to this company if needed;
    # cascade deletes recruiter_profiles, jobs, internships, and applications cleanly.
    linked_users = [rp.user for rp in RecruiterProfile.query.filter_by(company_id=company.id).all()]
    db.session.delete(company)
    for u in linked_users:
        if u and u.role == "recruiter":
            db.session.delete(u)
    db.session.commit()
    flash(f"Removed company '{name}' and its associated postings.", "info")
    return redirect(url_for("admin.manage_companies"))


@admin_bp.route("/jobs")
@login_required
@role_required("admin")
def manage_jobs():
    q = request.args.get("q", "").strip()
    status_filter = request.args.get("status", "").strip()
    query = Job.query.join(Company)
    if q:
        pattern = f"%{q}%"
        query = query.filter(
            or_(Job.title.ilike(pattern), Company.company_name.ilike(pattern))
        )
    if status_filter in {"active", "closed"}:
        query = query.filter(Job.status == status_filter)

    jobs = query.order_by(Job.created_at.desc()).all()
    return render_template(
        "admin/jobs.html", jobs=jobs, q=q, status_filter=status_filter
    )


@admin_bp.route("/jobs/<int:job_id>/toggle", methods=["POST"])
@login_required
@role_required("admin")
def toggle_job_status(job_id: int):
    job = db.get_or_404(Job, job_id)
    job.status = "closed" if job.status == "active" else "active"
    db.session.commit()
    flash(f"Job '{job.title}' set to {job.status}.", "info")
    return redirect(url_for("admin.manage_jobs"))


@admin_bp.route("/jobs/<int:job_id>/delete", methods=["POST"])
@login_required
@role_required("admin")
def delete_job(job_id: int):
    job = db.get_or_404(Job, job_id)
    title = job.title
    db.session.delete(job)
    db.session.commit()
    flash(f"Removed job posting '{title}'.", "info")
    return redirect(url_for("admin.manage_jobs"))


@admin_bp.route("/internships")
@login_required
@role_required("admin")
def manage_internships():
    q = request.args.get("q", "").strip()
    status_filter = request.args.get("status", "").strip()
    query = Internship.query.join(Company)
    if q:
        pattern = f"%{q}%"
        query = query.filter(
            or_(Internship.title.ilike(pattern), Company.company_name.ilike(pattern))
        )
    if status_filter in {"active", "closed"}:
        query = query.filter(Internship.status == status_filter)

    internships = query.order_by(Internship.created_at.desc()).all()
    return render_template(
        "admin/internships.html",
        internships=internships,
        q=q,
        status_filter=status_filter,
    )


@admin_bp.route("/internships/<int:internship_id>/toggle", methods=["POST"])
@login_required
@role_required("admin")
def toggle_internship_status(internship_id: int):
    internship = db.get_or_404(Internship, internship_id)
    internship.status = "closed" if internship.status == "active" else "active"
    db.session.commit()
    flash(f"Internship '{internship.title}' set to {internship.status}.", "info")
    return redirect(url_for("admin.manage_internships"))


@admin_bp.route("/internships/<int:internship_id>/delete", methods=["POST"])
@login_required
@role_required("admin")
def delete_internship(internship_id: int):
    internship = db.get_or_404(Internship, internship_id)
    title = internship.title
    db.session.delete(internship)
    db.session.commit()
    flash(f"Removed internship '{title}'.", "info")
    return redirect(url_for("admin.manage_internships"))


@admin_bp.route("/applications")
@login_required
@role_required("admin")
def manage_applications():
    type_filter = request.args.get("type", "").strip()
    status_filter = request.args.get("status", "").strip()

    query = Application.query
    if type_filter == "job":
        query = query.filter(Application.job_id.isnot(None))
    elif type_filter == "internship":
        query = query.filter(Application.internship_id.isnot(None))

    if status_filter in Application.VALID_STATUSES:
        query = query.filter(Application.application_status == status_filter)

    applications = query.order_by(Application.applied_at.desc()).all()
    return render_template(
        "admin/applications.html",
        applications=applications,
        type_filter=type_filter,
        status_filter=status_filter,
        valid_statuses=Application.VALID_STATUSES,
    )


@admin_bp.route("/applications/<int:app_id>/resume")
@login_required
@role_required("admin")
def download_resume(app_id: int):
    application = db.get_or_404(Application, app_id)
    file_path = resolve_resume_path(application.resume_path)
    if not file_path:
        flash("Resume file not found on server.", "warning")
        return redirect(url_for("admin.manage_applications"))
    return send_file(file_path, as_attachment=False, mimetype="application/pdf")
