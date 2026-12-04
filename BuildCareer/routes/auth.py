from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_user, logout_user

from extensions import db
from models import Company, RecruiterProfile, StudentProfile, User
from utils import is_safe_http_url, is_safe_redirect_target, is_valid_email

auth_bp = Blueprint("auth", __name__)


def _redirect_for_role(user: User):
    if user.role == "student":
        return redirect(url_for("student.dashboard"))
    if user.role == "recruiter":
        return redirect(url_for("recruiter.dashboard"))
    if user.role == "admin":
        return redirect(url_for("admin.dashboard"))
    return redirect(url_for("main.index"))


@auth_bp.route("/register/student", methods=["GET", "POST"])
def register_student():
    if current_user.is_authenticated:
        return _redirect_for_role(current_user)

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        college = request.form.get("college", "").strip()
        degree = request.form.get("degree", "").strip()
        branch = request.form.get("branch", "").strip()
        grad_year_raw = request.form.get("graduation_year", "").strip()
        skills = request.form.get("skills", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        errors = []
        if len(full_name) < 2:
            errors.append("Full name must be at least 2 characters.")
        if not is_valid_email(email):
            errors.append("Please enter a valid email address.")
        elif User.query.filter_by(email=email).first():
            errors.append("An account with this email already exists.")
        if len(password) < 8:
            errors.append("Password must be at least 8 characters long.")
        if password != confirm_password:
            errors.append("Passwords do not match.")

        grad_year = None
        if grad_year_raw:
            try:
                grad_year = int(grad_year_raw)
                if grad_year < 1990 or grad_year > 2035:
                    errors.append("Please enter a valid graduation year.")
            except ValueError:
                errors.append("Graduation year must be a number.")

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template("auth/register_student.html", form_data=request.form)

        user = User(
            full_name=full_name,
            email=email,
            role="student",
            phone=phone or None,
            account_status="active",
        )
        user.set_password(password)
        db.session.add(user)
        db.session.flush()

        profile = StudentProfile(
            user_id=user.id,
            college=college or None,
            degree=degree or None,
            branch=branch or None,
            graduation_year=grad_year,
            skills=skills or None,
        )
        db.session.add(profile)
        db.session.commit()

        login_user(user)
        flash("Student account created successfully. Welcome to BuildCareer!", "success")
        return redirect(url_for("student.dashboard"))

    return render_template("auth/register_student.html", form_data={})


@auth_bp.route("/register/recruiter", methods=["GET", "POST"])
def register_recruiter():
    if current_user.is_authenticated:
        return _redirect_for_role(current_user)

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        designation = request.form.get("designation", "").strip()
        company_name = request.form.get("company_name", "").strip()
        company_location = request.form.get("company_location", "").strip()
        company_website = request.form.get("company_website", "").strip()
        contact_email = request.form.get("contact_email", "").strip().lower()
        company_description = request.form.get("company_description", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        errors = []
        if len(full_name) < 2:
            errors.append("Full name must be at least 2 characters.")
        if not is_valid_email(email):
            errors.append("Please enter a valid work email address.")
        elif User.query.filter_by(email=email).first():
            errors.append("An account with this email already exists.")
        if len(company_name) < 2:
            errors.append("Company name is required.")
        if not is_safe_http_url(company_website):
            errors.append("Company website must start with http:// or https://.")
        if contact_email and not is_valid_email(contact_email):
            errors.append("Please provide a valid company contact email.")
        if len(password) < 8:
            errors.append("Password must be at least 8 characters long.")
        if password != confirm_password:
            errors.append("Passwords do not match.")

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template("auth/register_recruiter.html", form_data=request.form)

        user = User(
            full_name=full_name,
            email=email,
            role="recruiter",
            phone=phone or None,
            account_status="active",
        )
        user.set_password(password)
        db.session.add(user)
        db.session.flush()

        company = Company(
            company_name=company_name,
            description=company_description or None,
            website=company_website or None,
            location=company_location or None,
            contact_email=contact_email or email,
            is_demo=False,
        )
        db.session.add(company)
        db.session.flush()

        recruiter_profile = RecruiterProfile(
            user_id=user.id,
            company_id=company.id,
            designation=designation or "Recruiter",
        )
        db.session.add(recruiter_profile)
        db.session.commit()

        login_user(user)
        flash("Recruiter account and company profile created successfully.", "success")
        return redirect(url_for("recruiter.dashboard"))

    return render_template("auth/register_recruiter.html", form_data={})


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return _redirect_for_role(current_user)

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        next_url = request.form.get("next") or request.args.get("next")

        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(password):
            flash("Invalid email or password.", "danger")
            return render_template("auth/login.html", email=email)

        if user.account_status != "active":
            flash("Your account has been deactivated by an administrator.", "danger")
            return render_template("auth/login.html", email=email)

        login_user(user)
        flash(f"Signed in as {user.full_name}.", "success")

        if is_safe_redirect_target(next_url):
            return redirect(next_url)
        return _redirect_for_role(user)

    return render_template("auth/login.html", email="")


@auth_bp.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if current_user.is_authenticated:
        if current_user.role == "admin":
            return redirect(url_for("admin.dashboard"))
        return _redirect_for_role(current_user)

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email, role="admin").first()
        if not user or not user.check_password(password):
            flash("Invalid administrator credentials.", "danger")
            return render_template("auth/admin_login.html", email=email)

        if user.account_status != "active":
            flash("This administrator account is inactive.", "danger")
            return render_template("auth/admin_login.html", email=email)

        login_user(user)
        flash("Signed in to Administrator Console.", "success")
        return redirect(url_for("admin.dashboard"))

    return render_template("auth/admin_login.html", email="")


@auth_bp.route("/logout", methods=["POST"])
def logout():
    if current_user.is_authenticated:
        logout_user()
        flash("You have been signed out.", "info")
    return redirect(url_for("main.index"))
