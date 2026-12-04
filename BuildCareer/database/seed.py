from datetime import date, timedelta
from extensions import db
from models import (
    Company,
    Internship,
    Job,
    RecruiterProfile,
    StudentProfile,
    User,
)


def seed_demo_data() -> dict[str, int]:
    """
    Insert clearly marked demo companies, jobs, and internships for testing.
    Safe to call repeatedly; skips if demo listings already exist.
    """
    existing_demo = Company.query.filter_by(is_demo=True).first()
    if existing_demo:
        return {"companies": 0, "jobs": 0, "internships": 0}

    # Demo recruiter accounts (for optional local demo testing only)
    demo_users = [
        {
            "full_name": "Aarav Mehta (Demo Recruiter)",
            "email": "recruiter.northstar@demo.buildcareer.local",
            "phone": "+91-9876500101",
            "designation": "Technical Talent Lead",
            "company": {
                "company_name": "Northstar Software Labs (Demo)",
                "description": "Demo company record for academic testing. Builds cloud-native enterprise tools and developer platforms.",
                "website": "https://example.com/northstar-demo",
                "location": "Bengaluru, India",
                "contact_email": "careers.northstar@demo.buildcareer.local",
            },
        },
        {
            "full_name": "Priya Nair (Demo Recruiter)",
            "email": "recruiter.pixelcraft@demo.buildcareer.local",
            "phone": "+91-9876500102",
            "designation": "Engineering Manager",
            "company": {
                "company_name": "PixelCraft Digital Systems (Demo)",
                "description": "Demo company record for academic testing. Specializes in responsive web applications and design systems.",
                "website": "https://example.com/pixelcraft-demo",
                "location": "Pune, India",
                "contact_email": "careers.pixelcraft@demo.buildcareer.local",
            },
        },
        {
            "full_name": "Rohan Kulkarni (Demo Recruiter)",
            "email": "recruiter.dataweave@demo.buildcareer.local",
            "phone": "+91-9876500103",
            "designation": "Lead Data Hiring Partner",
            "company": {
                "company_name": "DataWeave Analytics (Demo)",
                "description": "Demo company record for academic testing. Focuses on business intelligence pipelines and applied analytics.",
                "website": "https://example.com/dataweave-demo",
                "location": "Hyderabad, India",
                "contact_email": "careers.dataweave@demo.buildcareer.local",
            },
        },
    ]

    recruiter_map: dict[str, RecruiterProfile] = {}

    for entry in demo_users:
        user = User.query.filter_by(email=entry["email"]).first()
        if not user:
            user = User(
                full_name=entry["full_name"],
                email=entry["email"],
                role="recruiter",
                phone=entry["phone"],
                account_status="active",
            )
            user.set_password("DemoRecruiter@123")
            db.session.add(user)
            db.session.flush()

        company = Company(
            company_name=entry["company"]["company_name"],
            description=entry["company"]["description"],
            website=entry["company"]["website"],
            location=entry["company"]["location"],
            contact_email=entry["company"]["contact_email"],
            is_demo=True,
        )
        db.session.add(company)
        db.session.flush()

        recruiter_profile = RecruiterProfile(
            user_id=user.id,
            company_id=company.id,
            designation=entry["designation"],
        )
        db.session.add(recruiter_profile)
        db.session.flush()
        recruiter_map[company.company_name] = recruiter_profile

    # Optional demo student account for testing application flows
    demo_student_email = "student.demo@demo.buildcareer.local"
    if not User.query.filter_by(email=demo_student_email).first():
        student_user = User(
            full_name="Ananya Sharma (Demo Student)",
            email=demo_student_email,
            role="student",
            phone="+91-9876500201",
            account_status="active",
        )
        student_user.set_password("DemoStudent@123")
        db.session.add(student_user)
        db.session.flush()

        db.session.add(
            StudentProfile(
                user_id=student_user.id,
                college="National Institute of Technology (Demo)",
                degree="B.Tech",
                branch="Computer Science and Engineering",
                graduation_year=2026,
                skills="Python, Flask, MySQL, HTML5, CSS3, JavaScript, Git",
                profile_summary="Final-year undergraduate interested in backend engineering and full-stack web development.",
            )
        )

    northstar = recruiter_map["Northstar Software Labs (Demo)"]
    pixelcraft = recruiter_map["PixelCraft Digital Systems (Demo)"]
    dataweave = recruiter_map["DataWeave Analytics (Demo)"]

    future_30 = date.today() + timedelta(days=30)
    future_45 = date.today() + timedelta(days=45)
    future_25 = date.today() + timedelta(days=25)

    demo_jobs = [
        Job(
            recruiter_id=northstar.id,
            company_id=northstar.company_id,
            title="Java Developer",
            category="Software Development",
            description="Join our core backend engineering team to design, build, and maintain scalable Java enterprise services and REST APIs.",
            responsibilities="Develop clean, testable Java modules and microservices.\nWrite optimized SQL queries and integrate relational databases.\nParticipate in code reviews and sprint planning.",
            qualifications="B.E./B.Tech or MCA in Computer Science or equivalent.\nStrong understanding of OOP, data structures, and relational databases.",
            skills="Java, Spring Boot, MySQL, REST APIs, Git",
            location="Bengaluru, India",
            employment_type="Full-time",
            salary="6.0 - 9.0 LPA",
            experience="0-2 Years",
            deadline=future_30,
            status="active",
            is_demo=True,
        ),
        Job(
            recruiter_id=northstar.id,
            company_id=northstar.company_id,
            title="Software Developer",
            category="Software Development",
            description="Work across backend services and web interfaces to deliver reliable business software for enterprise clients.",
            responsibilities="Implement server-side endpoints and database models.\nCollaborate with QA engineers to resolve defects.\nDocument system architecture and API specifications.",
            qualifications="Bachelor's degree in Computer Science, IT, or related field.\nProficiency in Python or Java and SQL fundamentals.",
            skills="Python, Flask, MySQL, SQLAlchemy, Git, Linux",
            location="Bengaluru, India",
            employment_type="Full-time",
            salary="5.5 - 8.5 LPA",
            experience="0-2 Years",
            deadline=future_45,
            status="active",
            is_demo=True,
        ),
        Job(
            recruiter_id=pixelcraft.id,
            company_id=pixelcraft.company_id,
            title="Frontend Developer",
            category="Web Development",
            description="Build accessible, responsive web interfaces using semantic HTML5, modern CSS3, and modular JavaScript.",
            responsibilities="Translate wireframes into responsive multi-device layouts.\nOptimize client-side performance and browser compatibility.\nCollaborate with backend developers on template integration.",
            qualifications="Degree in Computer Science or demonstrable web portfolio.\nSolid command of HTML5, CSS3, and vanilla JavaScript.",
            skills="HTML5, CSS3, JavaScript, Responsive Design, Accessibility",
            location="Pune, India",
            employment_type="Full-time",
            salary="4.8 - 7.2 LPA",
            experience="0-1 Years",
            deadline=future_30,
            status="active",
            is_demo=True,
        ),
    ]

    demo_internships = [
        Internship(
            recruiter_id=northstar.id,
            company_id=northstar.company_id,
            title="Python Developer Intern",
            category="Software Development",
            description="Six-month internship working alongside backend engineers on Flask web services, automated testing, and MySQL database queries.",
            responsibilities="Build Flask routes and SQLAlchemy database queries.\nWrite unit tests for authentication and form validation.\nAssist with bug triage and feature documentation.",
            skills="Python, Flask, MySQL, SQLAlchemy, Git",
            location="Bengaluru, India",
            duration="6 Months",
            stipend="18,000 / month",
            work_mode="Hybrid",
            eligibility="Final-year B.Tech / BCA / MCA students with strong Python basics.",
            deadline=future_25,
            status="active",
            is_demo=True,
        ),
        Internship(
            recruiter_id=pixelcraft.id,
            company_id=pixelcraft.company_id,
            title="Web Development Intern",
            category="Web Development",
            description="Hands-on internship focused on full-stack web page implementation using Jinja2 templates, CSS3, JavaScript, and backend form workflows.",
            responsibilities="Create clean responsive web pages and dashboard components.\nValidate forms on client and server sides.\nTest layouts across mobile, tablet, and desktop viewports.",
            skills="HTML5, CSS3, JavaScript, Jinja2, Python",
            location="Pune, India",
            duration="3 Months",
            stipend="15,000 / month",
            work_mode="Onsite",
            eligibility="Undergraduate students in CS/IT or recent graduates available full-time.",
            deadline=future_30,
            status="active",
            is_demo=True,
        ),
        Internship(
            recruiter_id=dataweave.id,
            company_id=dataweave.company_id,
            title="Data Analyst Intern",
            category="Data & Analytics",
            description="Learn structured data cleaning, SQL reporting, and exploratory analysis on real-world operational datasets.",
            responsibilities="Write SQL queries to aggregate and validate reporting metrics.\nPrepare clear analytical summaries using Python and spreadsheets.\nAssist senior analysts with weekly data quality checks.",
            skills="SQL, MySQL, Python, Excel, Data Visualization",
            location="Remote",
            duration="4 Months",
            stipend="16,000 / month",
            work_mode="Remote",
            eligibility="Students from CS, Statistics, Mathematics, or Engineering backgrounds.",
            deadline=future_45,
            status="active",
            is_demo=True,
        ),
    ]

    db.session.add_all(demo_jobs)
    db.session.add_all(demo_internships)
    db.session.commit()

    return {
        "companies": len(demo_users),
        "jobs": len(demo_jobs),
        "internships": len(demo_internships),
    }
