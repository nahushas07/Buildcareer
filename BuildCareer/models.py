from datetime import date, datetime, timezone
from flask_login import UserMixin
from sqlalchemy import CheckConstraint, UniqueConstraint
from werkzeug.security import check_password_hash, generate_password_hash

from extensions import db


def utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(
        db.Enum("student", "recruiter", "admin", name="user_roles"),
        nullable=False,
        index=True,
    )
    phone = db.Column(db.String(25), nullable=True)
    account_status = db.Column(
        db.Enum("active", "inactive", name="account_statuses"),
        nullable=False,
        default="active",
    )
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    student_profile = db.relationship(
        "StudentProfile",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )
    recruiter_profile = db.relationship(
        "RecruiterProfile",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    @property
    def is_active(self) -> bool:
        return self.account_status == "active"

    def __repr__(self) -> str:
        return f"<User {self.email} ({self.role})>"


class StudentProfile(db.Model):
    __tablename__ = "student_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    college = db.Column(db.String(180), nullable=True)
    degree = db.Column(db.String(100), nullable=True)
    branch = db.Column(db.String(100), nullable=True)
    graduation_year = db.Column(db.Integer, nullable=True)
    skills = db.Column(db.Text, nullable=True)
    resume_path = db.Column(db.String(255), nullable=True)
    profile_summary = db.Column(db.Text, nullable=True)

    user = db.relationship("User", back_populates="student_profile")
    applications = db.relationship(
        "Application",
        back_populates="student",
        cascade="all, delete-orphan",
        order_by="Application.applied_at.desc()",
    )

    def skill_list(self) -> list[str]:
        if not self.skills:
            return []
        return [item.strip() for item in self.skills.split(",") if item.strip()]

    def __repr__(self) -> str:
        return f"<StudentProfile user_id={self.user_id}>"


class Company(db.Model):
    __tablename__ = "companies"

    id = db.Column(db.Integer, primary_key=True)
    company_name = db.Column(db.String(180), nullable=False, index=True)
    description = db.Column(db.Text, nullable=True)
    website = db.Column(db.String(255), nullable=True)
    location = db.Column(db.String(150), nullable=True)
    contact_email = db.Column(db.String(150), nullable=True)
    is_demo = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    recruiters = db.relationship(
        "RecruiterProfile",
        back_populates="company",
        cascade="all, delete-orphan",
    )
    jobs = db.relationship(
        "Job",
        back_populates="company",
        cascade="all, delete-orphan",
    )
    internships = db.relationship(
        "Internship",
        back_populates="company",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<Company {self.company_name}>"


class RecruiterProfile(db.Model):
    __tablename__ = "recruiter_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    company_id = db.Column(
        db.Integer,
        db.ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
    )
    designation = db.Column(db.String(120), nullable=True)

    user = db.relationship("User", back_populates="recruiter_profile")
    company = db.relationship("Company", back_populates="recruiters")
    jobs = db.relationship(
        "Job",
        back_populates="recruiter",
        cascade="all, delete-orphan",
    )
    internships = db.relationship(
        "Internship",
        back_populates="recruiter",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<RecruiterProfile user_id={self.user_id} company_id={self.company_id}>"


class Job(db.Model):
    __tablename__ = "jobs"

    id = db.Column(db.Integer, primary_key=True)
    recruiter_id = db.Column(
        db.Integer,
        db.ForeignKey("recruiter_profiles.id", ondelete="CASCADE"),
        nullable=False,
    )
    company_id = db.Column(
        db.Integer,
        db.ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
    )
    title = db.Column(db.String(160), nullable=False, index=True)
    category = db.Column(db.String(100), nullable=False, default="Software Development", index=True)
    description = db.Column(db.Text, nullable=False)
    responsibilities = db.Column(db.Text, nullable=False)
    qualifications = db.Column(db.Text, nullable=False)
    skills = db.Column(db.String(300), nullable=False)
    location = db.Column(db.String(150), nullable=False, index=True)
    employment_type = db.Column(db.String(60), nullable=False, default="Full-time")
    salary = db.Column(db.String(100), nullable=True)
    experience = db.Column(db.String(100), nullable=False, default="0-2 Years")
    deadline = db.Column(db.Date, nullable=True)
    status = db.Column(
        db.Enum("active", "closed", name="listing_statuses"),
        nullable=False,
        default="active",
        index=True,
    )
    is_demo = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    recruiter = db.relationship("RecruiterProfile", back_populates="jobs")
    company = db.relationship("Company", back_populates="jobs")
    applications = db.relationship(
        "Application",
        back_populates="job",
        cascade="all, delete-orphan",
    )

    @property
    def is_accepting_applications(self) -> bool:
        if self.status != "active":
            return False
        if self.deadline and self.deadline < date.today():
            return False
        return True

    def skill_list(self) -> list[str]:
        return [item.strip() for item in self.skills.split(",") if item.strip()]

    def __repr__(self) -> str:
        return f"<Job {self.title}>"


class Internship(db.Model):
    __tablename__ = "internships"

    id = db.Column(db.Integer, primary_key=True)
    recruiter_id = db.Column(
        db.Integer,
        db.ForeignKey("recruiter_profiles.id", ondelete="CASCADE"),
        nullable=False,
    )
    company_id = db.Column(
        db.Integer,
        db.ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
    )
    title = db.Column(db.String(160), nullable=False, index=True)
    category = db.Column(db.String(100), nullable=False, default="Web Development", index=True)
    description = db.Column(db.Text, nullable=False)
    responsibilities = db.Column(db.Text, nullable=False)
    skills = db.Column(db.String(300), nullable=False)
    location = db.Column(db.String(150), nullable=False, index=True)
    duration = db.Column(db.String(80), nullable=False)
    stipend = db.Column(db.String(100), nullable=True)
    work_mode = db.Column(
        db.Enum("Remote", "Onsite", "Hybrid", name="work_modes"),
        nullable=False,
        default="Onsite",
    )
    eligibility = db.Column(db.Text, nullable=False)
    deadline = db.Column(db.Date, nullable=True)
    status = db.Column(
        db.Enum("active", "closed", name="internship_statuses"),
        nullable=False,
        default="active",
        index=True,
    )
    is_demo = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    recruiter = db.relationship("RecruiterProfile", back_populates="internships")
    company = db.relationship("Company", back_populates="internships")
    applications = db.relationship(
        "Application",
        back_populates="internship",
        cascade="all, delete-orphan",
    )

    @property
    def is_accepting_applications(self) -> bool:
        if self.status != "active":
            return False
        if self.deadline and self.deadline < date.today():
            return False
        return True

    def skill_list(self) -> list[str]:
        return [item.strip() for item in self.skills.split(",") if item.strip()]

    def __repr__(self) -> str:
        return f"<Internship {self.title}>"


class Application(db.Model):
    __tablename__ = "applications"

    VALID_STATUSES = (
        "Pending",
        "Under Review",
        "Shortlisted",
        "Rejected",
        "Selected",
    )

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.Integer,
        db.ForeignKey("student_profiles.id", ondelete="CASCADE"),
        nullable=False,
    )
    job_id = db.Column(
        db.Integer,
        db.ForeignKey("jobs.id", ondelete="CASCADE"),
        nullable=True,
    )
    internship_id = db.Column(
        db.Integer,
        db.ForeignKey("internships.id", ondelete="CASCADE"),
        nullable=True,
    )
    resume_path = db.Column(db.String(255), nullable=False)
    cover_letter = db.Column(db.Text, nullable=True)
    application_status = db.Column(
        db.Enum(*VALID_STATUSES, name="application_statuses"),
        nullable=False,
        default="Pending",
        index=True,
    )
    recruiter_notes = db.Column(db.Text, nullable=True)
    applied_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=utc_now,
        onupdate=utc_now,
    )

    __table_args__ = (
        CheckConstraint(
            "(job_id IS NOT NULL AND internship_id IS NULL) OR "
            "(job_id IS NULL AND internship_id IS NOT NULL)",
            name="ck_application_single_target",
        ),
        UniqueConstraint("student_id", "job_id", name="uq_application_student_job"),
        UniqueConstraint(
            "student_id", "internship_id", name="uq_application_student_internship"
        ),
    )

    student = db.relationship("StudentProfile", back_populates="applications")
    job = db.relationship("Job", back_populates="applications")
    internship = db.relationship("Internship", back_populates="applications")

    @property
    def opportunity_type(self) -> str:
        return "Job" if self.job_id is not None else "Internship"

    @property
    def opportunity(self):
        return self.job if self.job_id is not None else self.internship

    @property
    def can_withdraw(self) -> bool:
        return self.application_status in {"Pending", "Under Review"}

    def __repr__(self) -> str:
        target = f"job={self.job_id}" if self.job_id else f"internship={self.internship_id}"
        return f"<Application id={self.id} student={self.student_id} {target}>"


class ContactMessage(db.Model):
    __tablename__ = "contact_messages"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    subject = db.Column(db.String(180), nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    def __repr__(self) -> str:
        return f"<ContactMessage {self.subject}>"
