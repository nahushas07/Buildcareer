from functools import wraps
import os
import re
import uuid
from urllib.parse import urlparse

from flask import abort, current_app, flash, redirect, url_for
from flask_login import current_user
from werkzeug.utils import secure_filename


EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")

JOB_CATEGORIES = [
    "Software Development",
    "Web Development",
    "Data & Analytics",
    "Mobile Development",
    "Cloud & DevOps",
    "UI/UX Design",
    "Quality Assurance",
    "IT Support & Systems",
]


def role_required(*allowed_roles: str):
    """Decorator enforcing authenticated user role and active account status."""

    def decorator(view_func):
        @wraps(view_func)
        def wrapped(*args, **kwargs):
            if not current_user.is_authenticated:
                flash("Please sign in to continue.", "warning")
                return redirect(url_for("auth.login"))
            if current_user.account_status != "active":
                flash("Your account is currently inactive. Contact an administrator.", "danger")
                return redirect(url_for("auth.login"))
            if current_user.role not in allowed_roles:
                abort(403)
            return view_func(*args, **kwargs)

        return wrapped

    return decorator


def is_valid_email(email: str) -> bool:
    return bool(email and EMAIL_REGEX.match(email.strip()))


def is_safe_http_url(url: str) -> bool:
    """Validate optional website URLs to allow only http/https schemes."""
    if not url:
        return True
    parsed = urlparse(url.strip())
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def is_safe_redirect_target(target: str | None) -> bool:
    """Ensure next redirect URLs remain on the local origin."""
    if not target:
        return False
    parsed = urlparse(target)
    return not parsed.scheme and not parsed.netloc and target.startswith("/")


def save_resume_pdf(file_storage) -> tuple[str | None, str | None]:
    """
    Validate and save a PDF resume into UPLOAD_FOLDER with a randomized safe filename.
    Returns (relative_filename, error_message).
    """
    if not file_storage or not file_storage.filename:
        return None, "Please select a PDF file to upload."

    original_name = secure_filename(file_storage.filename)
    if "." not in original_name:
        return None, "Invalid filename. Please upload a .pdf file."

    ext = original_name.rsplit(".", 1)[1].lower()
    allowed = current_app.config.get("ALLOWED_RESUME_EXTENSIONS", {"pdf"})
    if ext not in allowed:
        return None, "Only PDF files (.pdf) are allowed for resumes."

    # Verify PDF magic header (%PDF-)
    header = file_storage.stream.read(5)
    file_storage.stream.seek(0)
    if header != b"%PDF-":
        return None, "Uploaded file does not appear to be a valid PDF document."

    upload_dir = os.path.abspath(current_app.config["UPLOAD_FOLDER"])
    os.makedirs(upload_dir, exist_ok=True)

    unique_name = f"{uuid.uuid4().hex}_{original_name}"
    destination = os.path.abspath(os.path.join(upload_dir, unique_name))

    if not destination.startswith(upload_dir + os.sep):
        return None, "Invalid file path."

    file_storage.save(destination)
    return unique_name, None


def resolve_resume_path(stored_filename: str | None) -> str | None:
    """Safely resolve a stored resume filename inside UPLOAD_FOLDER."""
    if not stored_filename:
        return None
    upload_dir = os.path.abspath(current_app.config["UPLOAD_FOLDER"])
    safe_name = os.path.basename(stored_filename)
    candidate = os.path.abspath(os.path.join(upload_dir, safe_name))
    if not candidate.startswith(upload_dir + os.sep):
        return None
    if not os.path.isfile(candidate):
        return None
    return candidate
