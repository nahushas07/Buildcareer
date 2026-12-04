from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user
from sqlalchemy import or_

from extensions import db
from models import Application, Company, ContactMessage, Internship, Job
from utils import JOB_CATEGORIES, is_valid_email

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    """Homepage displaying latest active jobs, internships, and category links."""
    latest_jobs = (
        Job.query.filter_by(status="active")
        .order_by(Job.created_at.desc())
        .limit(6)
        .all()
    )
    latest_internships = (
        Internship.query.filter_by(status="active")
        .order_by(Internship.created_at.desc())
        .limit(6)
        .all()
    )

    category_summary = []
    for cat in JOB_CATEGORIES:
        job_count = Job.query.filter_by(status="active", category=cat).count()
        internship_count = Internship.query.filter_by(status="active", category=cat).count()
        category_summary.append(
            {
                "name": cat,
                "jobs": job_count,
                "internships": internship_count,
                "total": job_count + internship_count,
            }
        )

    return render_template(
        "index.html",
        latest_jobs=latest_jobs,
        latest_internships=latest_internships,
        category_summary=category_summary,
    )


@main_bp.route("/search")
def hero_search():
    """Route homepage search queries to either jobs or internships listings."""
    search_type = request.args.get("type", "jobs")
    q = request.args.get("q", "").strip()
    location = request.args.get("location", "").strip()
    if search_type == "internships":
        return redirect(url_for("main.internships", q=q, location=location))
    return redirect(url_for("main.jobs", q=q, location=location))


@main_bp.route("/about")
def about():
    return render_template("about.html")


@main_bp.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()

        errors = []
        if len(name) < 2:
            errors.append("Please enter your full name.")
        if not is_valid_email(email):
            errors.append("Please provide a valid email address.")
        if len(subject) < 3:
            errors.append("Please enter a subject.")
        if len(message) < 10:
            errors.append("Please enter a message of at least 10 characters.")

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template(
                "contact.html",
                form_data={"name": name, "email": email, "subject": subject, "message": message},
            )

        msg = ContactMessage(name=name, email=email, subject=subject, message=message)
        db.session.add(msg)
        db.session.commit()
        flash("Thank you for contacting BuildCareer. Your message has been recorded.", "success")
        return redirect(url_for("main.contact"))

    return render_template("contact.html", form_data={})


@main_bp.route("/jobs")
def jobs():
    """Searchable and filterable public job listings."""
    q = request.args.get("q", "").strip()
    location = request.args.get("location", "").strip()
    employment_type = request.args.get("employment_type", "").strip()
    category = request.args.get("category", "").strip()
    page = request.args.get("page", 1, type=int)

    query = Job.query.join(Company).filter(Job.status == "active")

    if q:
        pattern = f"%{q}%"
        query = query.filter(
            or_(
                Job.title.ilike(pattern),
                Job.skills.ilike(pattern),
                Job.description.ilike(pattern),
                Company.company_name.ilike(pattern),
            )
        )
    if location:
        query = query.filter(Job.location.ilike(f"%{location}%"))
    if employment_type:
        query = query.filter(Job.employment_type == employment_type)
    if category:
        query = query.filter(Job.category == category)

    pagination = query.order_by(Job.created_at.desc()).paginate(
        page=page,
        per_page=current_app.config.get("ITEMS_PER_PAGE", 9),
        error_out=False,
    )

    return render_template(
        "jobs.html",
        jobs=pagination.items,
        pagination=pagination,
        filters={
            "q": q,
            "location": location,
            "employment_type": employment_type,
            "category": category,
        },
    )


@main_bp.route("/jobs/<int:job_id>")
def job_detail(job_id: int):
    job = db.get_or_404(Job, job_id)
    existing_application = None
    if current_user.is_authenticated and current_user.role == "student" and current_user.student_profile:
        existing_application = Application.query.filter_by(
            student_id=current_user.student_profile.id,
            job_id=job.id,
        ).first()

    return render_template(
        "job_detail.html",
        job=job,
        existing_application=existing_application,
    )


@main_bp.route("/internships")
def internships():
    """Searchable and filterable public internship listings."""
    q = request.args.get("q", "").strip()
    location = request.args.get("location", "").strip()
    work_mode = request.args.get("work_mode", "").strip()
    category = request.args.get("category", "").strip()
    duration = request.args.get("duration", "").strip()
    page = request.args.get("page", 1, type=int)

    query = Internship.query.join(Company).filter(Internship.status == "active")

    if q:
        pattern = f"%{q}%"
        query = query.filter(
            or_(
                Internship.title.ilike(pattern),
                Internship.skills.ilike(pattern),
                Internship.description.ilike(pattern),
                Company.company_name.ilike(pattern),
            )
        )
    if location:
        query = query.filter(Internship.location.ilike(f"%{location}%"))
    if work_mode:
        query = query.filter(Internship.work_mode == work_mode)
    if category:
        query = query.filter(Internship.category == category)
    if duration:
        query = query.filter(Internship.duration.ilike(f"%{duration}%"))

    pagination = query.order_by(Internship.created_at.desc()).paginate(
        page=page,
        per_page=current_app.config.get("ITEMS_PER_PAGE", 9),
        error_out=False,
    )

    return render_template(
        "internships.html",
        internships=pagination.items,
        pagination=pagination,
        filters={
            "q": q,
            "location": location,
            "work_mode": work_mode,
            "category": category,
            "duration": duration,
        },
    )


@main_bp.route("/internships/<int:internship_id>")
def internship_detail(internship_id: int):
    internship = db.get_or_404(Internship, internship_id)
    existing_application = None
    if current_user.is_authenticated and current_user.role == "student" and current_user.student_profile:
        existing_application = Application.query.filter_by(
            student_id=current_user.student_profile.id,
            internship_id=internship.id,
        ).first()

    return render_template(
        "internship_detail.html",
        internship=internship,
        existing_application=existing_application,
    )
