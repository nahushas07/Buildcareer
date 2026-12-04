from datetime import datetime, timezone
import os
import click
from flask import Flask, render_template

from config import config_by_name
from extensions import csrf, db, login_manager
from models import User
from utils import JOB_CATEGORIES


def create_app(config_name: str | None = None) -> Flask:
    """Application factory for BuildCareer."""
    app = Flask(__name__)
    env_name = config_name or os.environ.get("FLASK_ENV", "default")
    app.config.from_object(config_by_name.get(env_name, config_by_name["default"]))

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # Initialize Flask extensions
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    @login_manager.user_loader
    def load_user(user_id: str):
        try:
            user = db.session.get(User, int(user_id))
            if user and user.account_status == "active":
                return user
        except (TypeError, ValueError):
            return None
        return None

    # Register blueprints
    from routes.main import main_bp
    from routes.auth import auth_bp
    from routes.student import student_bp
    from routes.recruiter import recruiter_bp
    from routes.admin import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp, url_prefix="/student")
    app.register_blueprint(recruiter_bp, url_prefix="/recruiter")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    @app.context_processor
    def inject_globals():
        return {
            "current_year": datetime.now(timezone.utc).year,
            "job_categories": JOB_CATEGORIES,
        }

    # Error handlers
    @app.errorhandler(403)
    def forbidden(_error):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(413)
    def file_too_large(_error):
        return render_template("errors/413.html"), 413

    @app.errorhandler(500)
    def internal_error(_error):
        db.session.rollback()
        return render_template("errors/500.html"), 500

    # CLI commands for database initialization, admin bootstrap, and demo seeding
    @app.cli.command("init-db")
    def init_db_command():
        """Create all MySQL database tables defined in SQLAlchemy models."""
        db.create_all()
        click.echo("Initialized BuildCareer database tables.")

    @app.cli.command("seed-db")
    def seed_db_command():
        """Seed optional demo companies, jobs, and internships for testing."""
        from database.seed import seed_demo_data

        db.create_all()
        counts = seed_demo_data()
        click.echo(
            f"Demo seed complete: {counts['companies']} companies, "
            f"{counts['jobs']} jobs, {counts['internships']} internships added."
        )

    @app.cli.command("create-admin")
    @click.option("--name", default=None, help="Administrator full name.")
    @click.option("--email", default=None, help="Administrator email address.")
    @click.option("--password", default=None, help="Administrator password.")
    def create_admin_command(name: str | None, email: str | None, password: str | None):
        """Create an administrator account securely."""
        db.create_all()

        admin_name = name or os.environ.get("ADMIN_NAME") or click.prompt("Full name", default="Platform Administrator")
        admin_email = (email or os.environ.get("ADMIN_EMAIL") or click.prompt("Admin email")).strip().lower()
        admin_password = password or os.environ.get("ADMIN_PASSWORD") or click.prompt(
            "Admin password (min 8 chars)", hide_input=True, confirmation_prompt=True
        )

        if len(admin_password) < 8:
            raise click.ClickException("Password must be at least 8 characters long.")

        existing = User.query.filter_by(email=admin_email).first()
        if existing:
            if existing.role != "admin":
                raise click.ClickException(f"User {admin_email} already exists with role '{existing.role}'.")
            existing.full_name = admin_name
            existing.set_password(admin_password)
            existing.account_status = "active"
            db.session.commit()
            click.echo(f"Updated administrator account: {admin_email}")
            return

        admin_user = User(
            full_name=admin_name,
            email=admin_email,
            role="admin",
            account_status="active",
        )
        admin_user.set_password(admin_password)
        db.session.add(admin_user)
        db.session.commit()
        click.echo(f"Created administrator account: {admin_email}")

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")), debug=True)
