# BuildCareer — Online Job and Internship Portal

**Tagline:** Build Your Future, Find Your Opportunity  
**Project Title:** Development of a Web-Based Online Job and Internship Portal Using Python Full Stack Technology

BuildCareer is a full-stack web application built with **Python**, **Flask**, **MySQL**, **SQLAlchemy ORM**, and **Jinja2** templates. It connects students and job seekers with recruiters and companies offering verified job and internship opportunities, supported by role-based access control for Students, Recruiters, and Administrators.

---

## 1. Technology Stack

- **Backend:** Python 3.10+, Flask 3.1, Flask-SQLAlchemy, Flask-Login, Flask-WTF (CSRF)
- **Database:** MySQL 8.0+ with PyMySQL & SQLAlchemy ORM
- **Frontend:** HTML5, CSS3, Vanilla JavaScript, Jinja2 Server-Rendered Templates
- **Security:** Werkzeug password hashing, CSRF token enforcement, role-based route decorators, PDF-only resume validation (`%PDF-` signature + extension + 5 MB limit), and authorized file serving.

---

## 2. Project Structure

```text
BuildCareer/
├── app.py                   # Flask application factory, error handlers, CLI commands
├── config.py                # Environment-driven configuration & MySQL URI builder
├── extensions.py            # SQLAlchemy, LoginManager, and CSRFProtect instances
├── models.py                # Relational ORM models, foreign keys, and DB constraints
├── utils.py                 # Role decorators, validation helpers, PDF resume utilities
├── requirements.txt         # Python dependencies
├── .env.example             # Sample environment variables
├── README.md
├── database/
│   ├── schema.sql           # MySQL DDL script matching ORM models
│   └── seed.py              # Optional demo data seeder (clearly marked is_demo=True)
├── routes/
│   ├── __init__.py
│   ├── main.py              # Public pages, search, filters, job & internship details
│   ├── auth.py              # Student/Recruiter registration, login, admin login, logout
│   ├── student.py           # Student dashboard, profile, PDF resume upload, applications
│   ├── recruiter.py         # Recruiter dashboard, company profile, listings CRUD, review
│   └── admin.py             # Admin dashboard, account moderation, listings & applications
├── static/
│   ├── css/style.css        # Custom responsive CSS design system
│   └── js/script.js         # Drawer, dropdowns, confirmation dialogs, PDF checks
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── about.html
│   ├── contact.html
│   ├── jobs.html
│   ├── job_detail.html
│   ├── internships.html
│   ├── internship_detail.html
│   ├── auth/
│   ├── student/
│   ├── recruiter/
│   ├── admin/
│   ├── partials/
│   └── errors/
└── uploads/
    └── resumes/             # Stored PDF resumes (never exposed directly as static files)
```

---

## 3. MySQL Database Setup

1. Ensure MySQL Server (8.0+) is running locally.
2. Create the database:

```sql
CREATE DATABASE buildcareer_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
```

Alternatively, import the schema file directly:

```bash
mysql -u root -p < database/schema.sql
```

---

## 4. Environment Variable Setup

Inside the `BuildCareer/` directory, copy `.env.example` to `.env` and update your MySQL credentials and secret key:

```bash
cp .env.example .env
```

Example `.env`:

```ini
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=replace-with-a-secure-random-string

DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=buildcareer_db

ADMIN_EMAIL=admin@buildcareer.local
ADMIN_PASSWORD=YourStrongAdminPassword123
ADMIN_NAME=Platform Administrator
```

---

## 5. Installation & Running Locally

```bash
cd BuildCareer
python -m venv venv

# On Linux / macOS:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

pip install -r requirements.txt
```

Initialize the database tables:

```bash
flask --app app init-db
```

Create an Administrator account (uses `ADMIN_*` env vars or prompts interactively):

```bash
flask --app app create-admin
```

*(Optional)* Seed clearly marked demo companies, jobs, and internships for testing:

```bash
flask --app app seed-db
```

Start the Flask development server:

```bash
flask --app app run --debug
```

Open `http://127.0.0.1:5000` in your browser.

---

## 6. Optional Demo Accounts (Only Created If You Run `flask seed-db`)

- **Demo Student:** `student.demo@demo.buildcareer.local` / `DemoStudent@123`
- **Demo Recruiters:**
  - `recruiter.northstar@demo.buildcareer.local` / `DemoRecruiter@123`
  - `recruiter.pixelcraft@demo.buildcareer.local` / `DemoRecruiter@123`
  - `recruiter.dataweave@demo.buildcareer.local` / `DemoRecruiter@123`

All demo listings carry `is_demo = True` and are labeled **Demo Listing** in the UI so they remain clearly distinguishable from user-created records.

---

## 7. Testing Checklist

1. **Authentication & RBAC:**
   - Register a new student at `/register/student` and verify redirect to `/student/dashboard`.
   - Confirm students receive `403 Forbidden` when visiting `/recruiter/dashboard` or `/admin/dashboard`.
   - Register a new recruiter at `/register/recruiter` and verify company creation.
   - Sign in as Admin at `/admin/login` using the account created via `flask create-admin`.
2. **Jobs, Internships & Search:**
   - Publish a job and an internship from the recruiter dashboard.
   - Filter on `/jobs` and `/internships` by keyword, location, employment type / work mode, and category.
3. **Resume Upload & Applications:**
   - Upload a non-PDF file on `/student/resume` and verify rejection; upload a valid PDF (< 5 MB) and confirm storage.
   - Apply to a job/internship, confirm duplicate applications are blocked, and verify the recruiter can view the applicant and open the PDF resume.
   - Update status (`Under Review` -> `Shortlisted` -> `Selected`) as the recruiter and confirm the student sees the updated status on `/student/applications`.
   - Withdraw a `Pending` application as a student and verify deletion.
4. **Admin Moderation:**
   - Deactivate a student or recruiter from `/admin/students` or `/admin/recruiters` and verify login is blocked while inactive.
   - Close or delete a listing from `/admin/jobs` or `/admin/internships`.
