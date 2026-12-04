import React, { useMemo, useState } from "react";
import {
  Briefcase,
  Building2,
  CheckCircle2,
  Database,
  FileText,
  FolderTree,
  GraduationCap,
  Lock,
  Search,
  ShieldCheck,
  Terminal,
  UserCheck,
} from "lucide-react";

type ViewMode = "portal" | "architecture";
type PortalPage = "home" | "jobs" | "internships" | "student" | "recruiter" | "admin";

interface DemoJob {
  id: number;
  title: string;
  company: string;
  location: string;
  type: string;
  category: string;
  salary: string;
  experience: string;
  skills: string[];
  description: string;
}

interface DemoInternship {
  id: number;
  title: string;
  company: string;
  location: string;
  mode: "Remote" | "Onsite" | "Hybrid";
  duration: string;
  stipend: string;
  category: string;
  skills: string[];
  description: string;
}

const DEMO_JOBS: DemoJob[] = [
  {
    id: 1,
    title: "Java Developer",
    company: "Northstar Software Labs (Demo)",
    location: "Bengaluru, India",
    type: "Full-time",
    category: "Software Development",
    salary: "6.0 - 9.0 LPA",
    experience: "0-2 Years",
    skills: ["Java", "Spring Boot", "MySQL", "REST APIs", "Git"],
    description:
      "Design, build, and maintain scalable Java enterprise services and relational database integrations.",
  },
  {
    id: 2,
    title: "Software Developer",
    company: "Northstar Software Labs (Demo)",
    location: "Bengaluru, India",
    type: "Full-time",
    category: "Software Development",
    salary: "5.5 - 8.5 LPA",
    experience: "0-2 Years",
    skills: ["Python", "Flask", "MySQL", "SQLAlchemy", "Linux"],
    description:
      "Build backend endpoints, ORM models, and reliable business workflows across web services.",
  },
  {
    id: 3,
    title: "Frontend Developer",
    company: "PixelCraft Digital Systems (Demo)",
    location: "Pune, India",
    type: "Full-time",
    category: "Web Development",
    salary: "4.8 - 7.2 LPA",
    experience: "0-1 Years",
    skills: ["HTML5", "CSS3", "JavaScript", "Accessibility"],
    description:
      "Craft accessible, responsive web interfaces using semantic HTML5, modern CSS3, and modular JavaScript.",
  },
];

const DEMO_INTERNSHIPS: DemoInternship[] = [
  {
    id: 1,
    title: "Python Developer Intern",
    company: "Northstar Software Labs (Demo)",
    location: "Bengaluru, India",
    mode: "Hybrid",
    duration: "6 Months",
    stipend: "18,000 / month",
    category: "Software Development",
    skills: ["Python", "Flask", "MySQL", "SQLAlchemy"],
    description:
      "Work alongside backend engineers on Flask routes, SQLAlchemy models, and automated validation tests.",
  },
  {
    id: 2,
    title: "Web Development Intern",
    company: "PixelCraft Digital Systems (Demo)",
    location: "Pune, India",
    mode: "Onsite",
    duration: "3 Months",
    stipend: "15,000 / month",
    category: "Web Development",
    skills: ["HTML5", "CSS3", "JavaScript", "Jinja2"],
    description:
      "Build responsive Jinja2 templates, multi-device dashboard layouts, and client/server form validation.",
  },
  {
    id: 3,
    title: "Data Analyst Intern",
    company: "DataWeave Analytics (Demo)",
    location: "Remote",
    mode: "Remote",
    duration: "4 Months",
    stipend: "16,000 / month",
    category: "Data & Analytics",
    skills: ["SQL", "MySQL", "Python", "Excel"],
    description:
      "Perform structured SQL reporting, dataset cleaning, and exploratory analysis on operational metrics.",
  },
];

const FOLDER_TREE = `BuildCareer/
├── app.py                   # Flask app factory, error handlers, CLI commands
├── config.py                # MySQL URI builder & session/CSRF settings
├── extensions.py            # SQLAlchemy, LoginManager, CSRFProtect
├── models.py                # 8 relational SQLAlchemy models + constraints
├── utils.py                 # RBAC decorators, email/URL & PDF validation
├── requirements.txt         # Flask, Flask-SQLAlchemy, Flask-Login, PyMySQL
├── .env.example             # DB_HOST, DB_USER, DB_PASSWORD, SECRET_KEY
├── README.md                # MySQL setup, CLI commands, testing guide
├── database/
│   ├── schema.sql           # MySQL 8 DDL matching SQLAlchemy models
│   └── seed.py              # Optional demo data seeder (is_demo=True)
├── routes/
│   ├── main.py              # Home, About, Contact, Jobs, Internships
│   ├── auth.py              # Student/Recruiter register, login, admin login
│   ├── student.py           # Profile, PDF resume upload, apply, withdraw
│   ├── recruiter.py         # Company profile, CRUD listings, applicant review
│   └── admin.py             # User activation, moderation, application overview
├── static/
│   ├── css/style.css        # Responsive recruitment portal stylesheet
│   └── js/script.js         # Nav drawer, confirmations, PDF size/type checks
├── templates/
│   ├── base.html, index.html, about.html, contact.html
│   ├── jobs.html, job_detail.html, internships.html, internship_detail.html
│   ├── auth/, student/, recruiter/, admin/, partials/, errors/
└── uploads/resumes/         # Protected PDF resume storage`;

export default function App() {
  const [viewMode, setViewMode] = useState<ViewMode>("portal");
  const [page, setPage] = useState<PortalPage>("home");
  const [searchQuery, setSearchQuery] = useState("");
  const [locationQuery, setLocationQuery] = useState("");
  const [searchType, setSearchType] = useState<"jobs" | "internships">("jobs");
  const [appliedIds, setAppliedIds] = useState<string[]>(["job-1"]);
  const [demoStatuses, setDemoStatuses] = useState<Record<string, string>>({
    "job-1": "Shortlisted",
    "intern-1": "Pending",
  });

  const filteredJobs = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    const loc = locationQuery.trim().toLowerCase();
    return DEMO_JOBS.filter((job) => {
      const matchQ =
        !q ||
        job.title.toLowerCase().includes(q) ||
        job.company.toLowerCase().includes(q) ||
        job.skills.some((s) => s.toLowerCase().includes(q));
      const matchLoc = !loc || job.location.toLowerCase().includes(loc);
      return matchQ && matchLoc;
    });
  }, [searchQuery, locationQuery]);

  const filteredInternships = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    const loc = locationQuery.trim().toLowerCase();
    return DEMO_INTERNSHIPS.filter((item) => {
      const matchQ =
        !q ||
        item.title.toLowerCase().includes(q) ||
        item.company.toLowerCase().includes(q) ||
        item.skills.some((s) => s.toLowerCase().includes(q));
      const matchLoc =
        !loc ||
        item.location.toLowerCase().includes(loc) ||
        item.mode.toLowerCase().includes(loc);
      return matchQ && matchLoc;
    });
  }, [searchQuery, locationQuery]);

  const handleHeroSearch = (e: React.FormEvent) => {
    e.preventDefault();
    setPage(searchType);
  };

  const handleDemoApply = (key: string) => {
    if (!appliedIds.includes(key)) {
      setAppliedIds((prev) => [...prev, key]);
      setDemoStatuses((prev) => ({ ...prev, [key]: "Pending" }));
    }
  };

  return (
    <div className="min-h-screen flex flex-col bg-slate-50 text-slate-700">
      {/* Workspace Bar explaining Flask + MySQL project location */}
      <div className="bg-slate-900 text-slate-100 text-xs py-2 px-4 border-b border-slate-800">
        <div className="max-w-6xl mx-auto flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <Terminal className="w-3.5 h-3.5 text-blue-400 shrink-0" />
            <span>
              Complete <strong>Python + Flask + MySQL + Jinja2</strong> source code is generated in{" "}
              <code className="font-mono text-blue-300">/BuildCareer/</code>.
            </span>
          </div>
          <div className="flex items-center gap-1 bg-slate-800 p-0.5 rounded-md">
            <button
              type="button"
              onClick={() => setViewMode("portal")}
              className={`px-2.5 py-1 rounded text-xs font-medium transition-colors whitespace-nowrap ${
                viewMode === "portal"
                  ? "bg-blue-600 text-white"
                  : "text-slate-300 hover:text-white"
              }`}
            >
              Portal UI Preview
            </button>
            <button
              type="button"
              onClick={() => setViewMode("architecture")}
              className={`px-2.5 py-1 rounded text-xs font-medium transition-colors whitespace-nowrap ${
                viewMode === "architecture"
                  ? "bg-blue-600 text-white"
                  : "text-slate-300 hover:text-white"
              }`}
            >
              Flask Architecture &amp; MySQL Setup
            </button>
          </div>
        </div>
      </div>

      {viewMode === "portal" ? (
        <>
          {/* 3-Zone Top Bar */}
          <header className="bg-white border-b border-slate-200 sticky top-0 z-30">
            <div className="max-w-6xl mx-auto px-5 h-16 flex items-center justify-between gap-8">
              <button
                type="button"
                onClick={() => setPage("home")}
                className="text-lg font-bold tracking-tight text-slate-900 whitespace-nowrap shrink-0 cursor-pointer"
              >
                BuildCareer
              </button>

              <nav className="hidden md:flex items-center gap-6 text-sm font-medium">
                {(
                  [
                    ["home", "Home"],
                    ["jobs", "Find Jobs"],
                    ["internships", "Internships"],
                    ["student", "Student View"],
                    ["recruiter", "Recruiter View"],
                  ] as [PortalPage, string][]
                ).map(([key, label]) => (
                  <button
                    key={key}
                    type="button"
                    onClick={() => setPage(key)}
                    className={`whitespace-nowrap shrink-0 pb-0.5 border-b-2 transition-colors cursor-pointer ${
                      page === key
                        ? "text-slate-900 border-blue-700"
                        : "text-slate-600 border-transparent hover:text-slate-900"
                    }`}
                  >
                    {label}
                  </button>
                ))}
              </nav>

              <div className="flex items-center gap-2 shrink-0">
                <button
                  type="button"
                  onClick={() => setPage("admin")}
                  className="px-3.5 py-1.5 text-xs font-medium rounded-md border border-slate-300 bg-white text-slate-800 hover:bg-slate-50 whitespace-nowrap cursor-pointer"
                >
                  Admin Console
                </button>
              </div>
            </div>
          </header>

          <main className="flex-1">
            {page === "home" && (
              <>
                <section className="bg-white border-b border-slate-200 py-14">
                  <div className="max-w-6xl mx-auto px-5">
                    <div className="max-w-3xl">
                      <h1 className="text-3xl sm:text-5xl font-bold tracking-tight text-slate-900 mb-4">
                        Build Your Career. Find Your Opportunity.
                      </h1>
                      <p className="text-base sm:text-lg text-slate-600 mb-8 max-w-2xl">
                        Discover jobs and internships, connect with recruiters, and take the next step in your professional journey.
                      </p>

                      <form
                        onSubmit={handleHeroSearch}
                        className="grid grid-cols-1 md:grid-cols-4 gap-2.5 bg-slate-50 border border-slate-200 rounded-lg p-3 mb-5"
                      >
                        <input
                          type="text"
                          value={searchQuery}
                          onChange={(e) => setSearchQuery(e.target.value)}
                          placeholder="Title, skills, or company"
                          className="px-3 py-2 text-sm bg-white border border-slate-300 rounded-md text-slate-900"
                        />
                        <input
                          type="text"
                          value={locationQuery}
                          onChange={(e) => setLocationQuery(e.target.value)}
                          placeholder="Location (Bengaluru, Remote)"
                          className="px-3 py-2 text-sm bg-white border border-slate-300 rounded-md text-slate-900"
                        />
                        <select
                          value={searchType}
                          onChange={(e) => setSearchType(e.target.value as "jobs" | "internships")}
                          className="px-3 py-2 text-sm bg-white border border-slate-300 rounded-md text-slate-900"
                        >
                          <option value="jobs">Jobs</option>
                          <option value="internships">Internships</option>
                        </select>
                        <button
                          type="submit"
                          className="inline-flex items-center justify-center gap-1.5 px-4 py-2 text-sm font-medium text-white bg-blue-700 hover:bg-blue-800 rounded-md cursor-pointer"
                        >
                          <Search className="w-4 h-4" />
                          Search
                        </button>
                      </form>

                      <div className="flex flex-wrap gap-3">
                        <button
                          type="button"
                          onClick={() => setPage("jobs")}
                          className="px-4 py-2 text-sm font-medium text-white bg-blue-700 hover:bg-blue-800 rounded-md cursor-pointer"
                        >
                          Browse Jobs
                        </button>
                        <button
                          type="button"
                          onClick={() => setPage("internships")}
                          className="px-4 py-2 text-sm font-medium text-slate-800 bg-white border border-slate-300 hover:bg-slate-50 rounded-md cursor-pointer"
                        >
                          Explore Internships
                        </button>
                      </div>
                    </div>
                  </div>
                </section>

                <section className="py-12">
                  <div className="max-w-6xl mx-auto px-5">
                    <div className="flex items-end justify-between gap-4 mb-6">
                      <div>
                        <h2 className="text-2xl font-semibold text-slate-900">
                          Latest Job Opportunities
                        </h2>
                        <p className="text-sm text-slate-500">
                          Sample demo listings included in <code className="font-mono">database/seed.py</code>.
                        </p>
                      </div>
                      <button
                        type="button"
                        onClick={() => setPage("jobs")}
                        className="text-sm font-medium text-blue-700 hover:underline cursor-pointer"
                      >
                        View All Jobs
                      </button>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
                      {DEMO_JOBS.map((job) => (
                        <div
                          key={job.id}
                          className="bg-white border border-slate-200 rounded-lg p-5 flex flex-col justify-between gap-4"
                        >
                          <div>
                            <h3 className="text-base font-semibold text-slate-900 mb-1">
                              {job.title}
                            </h3>
                            <div className="text-sm font-medium text-slate-700 mb-2">
                              {job.company}
                            </div>
                            <div className="text-xs text-slate-500 flex flex-wrap items-center gap-1.5">
                              <span>{job.location}</span>
                              <span>·</span>
                              <span>{job.type}</span>
                              <span>·</span>
                              <span>{job.salary}</span>
                            </div>
                          </div>
                          <div className="pt-3 border-t border-slate-100 flex items-center justify-between">
                            <span className="text-xs text-slate-500">Demo Listing</span>
                            <button
                              type="button"
                              onClick={() => handleDemoApply(`job-${job.id}`)}
                              className="px-3 py-1.5 text-xs font-medium rounded-md border border-slate-300 hover:bg-slate-50 text-slate-800 cursor-pointer"
                            >
                              {appliedIds.includes(`job-${job.id}`) ? "Applied" : "Apply Demo"}
                            </button>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                </section>

                <section className="py-12 bg-white border-t border-slate-200">
                  <div className="max-w-6xl mx-auto px-5">
                    <div className="flex items-end justify-between gap-4 mb-6">
                      <div>
                        <h2 className="text-2xl font-semibold text-slate-900">
                          Latest Internship Opportunities
                        </h2>
                        <p className="text-sm text-slate-500">
                          Structured internships with work mode, duration, and stipend details.
                        </p>
                      </div>
                      <button
                        type="button"
                        onClick={() => setPage("internships")}
                        className="text-sm font-medium text-blue-700 hover:underline cursor-pointer"
                      >
                        View All Internships
                      </button>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
                      {DEMO_INTERNSHIPS.map((intern) => (
                        <div
                          key={intern.id}
                          className="bg-slate-50 border border-slate-200 rounded-lg p-5 flex flex-col justify-between gap-4"
                        >
                          <div>
                            <h3 className="text-base font-semibold text-slate-900 mb-1">
                              {intern.title}
                            </h3>
                            <div className="text-sm font-medium text-slate-700 mb-2">
                              {intern.company}
                            </div>
                            <div className="text-xs text-slate-500 flex flex-wrap items-center gap-1.5">
                              <span>{intern.mode}</span>
                              <span>·</span>
                              <span>{intern.duration}</span>
                              <span>·</span>
                              <span>{intern.stipend}</span>
                            </div>
                          </div>
                          <div className="pt-3 border-t border-slate-200 flex items-center justify-between">
                            <span className="text-xs text-slate-500">{intern.location}</span>
                            <button
                              type="button"
                              onClick={() => handleDemoApply(`intern-${intern.id}`)}
                              className="px-3 py-1.5 text-xs font-medium rounded-md border border-slate-300 bg-white hover:bg-slate-100 text-slate-800 cursor-pointer"
                            >
                              {appliedIds.includes(`intern-${intern.id}`) ? "Applied" : "Apply Demo"}
                            </button>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                </section>
              </>
            )}

            {page === "jobs" && (
              <section className="py-10">
                <div className="max-w-6xl mx-auto px-5">
                  <h1 className="text-2xl font-bold text-slate-900 mb-2">Job Listings</h1>
                  <p className="text-sm text-slate-500 mb-6">
                    Interactive preview of <code className="font-mono">/jobs</code> template &amp; filter logic.
                  </p>

                  <div className="grid grid-cols-1 md:grid-cols-3 gap-3 bg-white border border-slate-200 rounded-lg p-4 mb-6">
                    <input
                      type="text"
                      value={searchQuery}
                      onChange={(e) => setSearchQuery(e.target.value)}
                      placeholder="Filter by title or skill..."
                      className="px-3 py-2 text-sm border border-slate-300 rounded-md"
                    />
                    <input
                      type="text"
                      value={locationQuery}
                      onChange={(e) => setLocationQuery(e.target.value)}
                      placeholder="Filter by location..."
                      className="px-3 py-2 text-sm border border-slate-300 rounded-md"
                    />
                    <button
                      type="button"
                      onClick={() => {
                        setSearchQuery("");
                        setLocationQuery("");
                      }}
                      className="px-4 py-2 text-sm font-medium border border-slate-300 rounded-md hover:bg-slate-50 cursor-pointer"
                    >
                      Reset Filters
                    </button>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
                    {filteredJobs.map((job) => (
                      <div key={job.id} className="bg-white border border-slate-200 rounded-lg p-5">
                        <h2 className="text-base font-semibold text-slate-900 mb-1">{job.title}</h2>
                        <div className="text-sm text-slate-700 mb-2">{job.company}</div>
                        <p className="text-sm text-slate-600 mb-3">{job.description}</p>
                        <div className="text-xs text-slate-500 mb-4">
                          {job.location} · {job.type} · {job.experience} · {job.salary}
                        </div>
                        <button
                          type="button"
                          onClick={() => handleDemoApply(`job-${job.id}`)}
                          className="w-full py-2 text-xs font-medium rounded-md bg-blue-700 text-white hover:bg-blue-800 cursor-pointer"
                        >
                          {appliedIds.includes(`job-${job.id}`) ? "Already Applied" : "Submit Application"}
                        </button>
                      </div>
                    ))}
                  </div>
                </div>
              </section>
            )}

            {page === "internships" && (
              <section className="py-10">
                <div className="max-w-6xl mx-auto px-5">
                  <h1 className="text-2xl font-bold text-slate-900 mb-2">Internship Listings</h1>
                  <p className="text-sm text-slate-500 mb-6">
                    Interactive preview of <code className="font-mono">/internships</code> template &amp; filter logic.
                  </p>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
                    {filteredInternships.map((item) => (
                      <div key={item.id} className="bg-white border border-slate-200 rounded-lg p-5">
                        <h2 className="text-base font-semibold text-slate-900 mb-1">{item.title}</h2>
                        <div className="text-sm text-slate-700 mb-2">{item.company}</div>
                        <p className="text-sm text-slate-600 mb-3">{item.description}</p>
                        <div className="text-xs text-slate-500 mb-4">
                          {item.mode} · {item.duration} · {item.stipend} · {item.location}
                        </div>
                        <button
                          type="button"
                          onClick={() => handleDemoApply(`intern-${item.id}`)}
                          className="w-full py-2 text-xs font-medium rounded-md bg-blue-700 text-white hover:bg-blue-800 cursor-pointer"
                        >
                          {appliedIds.includes(`intern-${item.id}`) ? "Already Applied" : "Apply for Internship"}
                        </button>
                      </div>
                    ))}
                  </div>
                </div>
              </section>
            )}

            {page === "student" && (
              <section className="py-10">
                <div className="max-w-6xl mx-auto px-5">
                  <div className="flex items-center gap-2 mb-6">
                    <GraduationCap className="w-5 h-5 text-blue-700" />
                    <h1 className="text-2xl font-bold text-slate-900">Student Dashboard Preview</h1>
                  </div>
                  <div className="grid grid-cols-1 sm:grid-cols-4 gap-4 mb-6">
                    <div className="bg-white border border-slate-200 rounded-lg p-4">
                      <div className="text-xs text-slate-500">Applications</div>
                      <div className="text-2xl font-bold text-slate-900 tabular-nums">{appliedIds.length}</div>
                    </div>
                    <div className="bg-white border border-slate-200 rounded-lg p-4">
                      <div className="text-xs text-slate-500">Resume Format</div>
                      <div className="text-base font-semibold text-slate-900 mt-1">PDF Verified</div>
                    </div>
                    <div className="bg-white border border-slate-200 rounded-lg p-4">
                      <div className="text-xs text-slate-500">Duplicate Guard</div>
                      <div className="text-base font-semibold text-slate-900 mt-1">Unique DB Key</div>
                    </div>
                    <div className="bg-white border border-slate-200 rounded-lg p-4">
                      <div className="text-xs text-slate-500">Flask Blueprint</div>
                      <div className="text-base font-semibold text-slate-900 mt-1">/student/*</div>
                    </div>
                  </div>
                  <div className="bg-white border border-slate-200 rounded-lg overflow-hidden">
                    <table className="w-full text-sm text-left">
                      <thead className="bg-slate-100 text-slate-900 border-b border-slate-200">
                        <tr>
                          <th className="py-3 px-4 font-semibold">Applied Opportunity</th>
                          <th className="py-3 px-4 font-semibold">Company</th>
                          <th className="py-3 px-4 font-semibold">Status</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-200">
                        {appliedIds.map((key) => {
                          const isJob = key.startsWith("job-");
                          const num = Number(key.split("-")[1]);
                          const opp = isJob
                            ? DEMO_JOBS.find((j) => j.id === num)
                            : DEMO_INTERNSHIPS.find((i) => i.id === num);
                          if (!opp) return null;
                          return (
                            <tr key={key}>
                              <td className="py-3 px-4 font-medium text-slate-900">{opp.title}</td>
                              <td className="py-3 px-4 text-slate-600">{opp.company}</td>
                              <td className="py-3 px-4">
                                <span className="inline-block px-2 py-0.5 text-xs font-semibold rounded bg-blue-50 text-blue-700">
                                  {demoStatuses[key] || "Pending"}
                                </span>
                              </td>
                            </tr>
                          );
                        })}
                      </tbody>
                    </table>
                  </div>
                </div>
              </section>
            )}

            {page === "recruiter" && (
              <section className="py-10">
                <div className="max-w-6xl mx-auto px-5">
                  <div className="flex items-center gap-2 mb-6">
                    <Building2 className="w-5 h-5 text-blue-700" />
                    <h1 className="text-2xl font-bold text-slate-900">Recruiter Applicant Review Preview</h1>
                  </div>
                  <div className="bg-white border border-slate-200 rounded-lg overflow-hidden">
                    <table className="w-full text-sm text-left">
                      <thead className="bg-slate-100 text-slate-900 border-b border-slate-200">
                        <tr>
                          <th className="py-3 px-4 font-semibold">Candidate</th>
                          <th className="py-3 px-4 font-semibold">Opportunity</th>
                          <th className="py-3 px-4 font-semibold">Status Control</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-200">
                        {appliedIds.map((key) => {
                          const isJob = key.startsWith("job-");
                          const num = Number(key.split("-")[1]);
                          const opp = isJob
                            ? DEMO_JOBS.find((j) => j.id === num)
                            : DEMO_INTERNSHIPS.find((i) => i.id === num);
                          if (!opp) return null;
                          return (
                            <tr key={key}>
                              <td className="py-3 px-4 font-medium text-slate-900">
                                Ananya Sharma (Demo Student)
                              </td>
                              <td className="py-3 px-4 text-slate-600">{opp.title}</td>
                              <td className="py-3 px-4">
                                <select
                                  value={demoStatuses[key] || "Pending"}
                                  onChange={(e) =>
                                    setDemoStatuses((prev) => ({ ...prev, [key]: e.target.value }))
                                  }
                                  className="px-2.5 py-1 text-xs border border-slate-300 rounded-md bg-white text-slate-900"
                                >
                                  <option value="Pending">Pending</option>
                                  <option value="Under Review">Under Review</option>
                                  <option value="Shortlisted">Shortlisted</option>
                                  <option value="Rejected">Rejected</option>
                                  <option value="Selected">Selected</option>
                                </select>
                              </td>
                            </tr>
                          );
                        })}
                      </tbody>
                    </table>
                  </div>
                </div>
              </section>
            )}

            {page === "admin" && (
              <section className="py-10">
                <div className="max-w-6xl mx-auto px-5">
                  <div className="flex items-center gap-2 mb-6">
                    <ShieldCheck className="w-5 h-5 text-blue-700" />
                    <h1 className="text-2xl font-bold text-slate-900">Administrator Console Overview</h1>
                  </div>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div className="bg-white border border-slate-200 rounded-lg p-5">
                      <UserCheck className="w-5 h-5 text-blue-700 mb-2" />
                      <h2 className="font-semibold text-slate-900 mb-1">User Account Control</h2>
                      <p className="text-sm text-slate-600">
                        Activate or deactivate student and recruiter accounts in <code className="font-mono">/admin/students</code> &amp; <code className="font-mono">/admin/recruiters</code>.
                      </p>
                    </div>
                    <div className="bg-white border border-slate-200 rounded-lg p-5">
                      <Briefcase className="w-5 h-5 text-blue-700 mb-2" />
                      <h2 className="font-semibold text-slate-900 mb-1">Listing Moderation</h2>
                      <p className="text-sm text-slate-600">
                        Inspect, close, or remove inappropriate job, internship, and company records across the portal.
                      </p>
                    </div>
                    <div className="bg-white border border-slate-200 rounded-lg p-5">
                      <Lock className="w-5 h-5 text-blue-700 mb-2" />
                      <h2 className="font-semibold text-slate-900 mb-1">Strict RBAC Protection</h2>
                      <p className="text-sm text-slate-600">
                        Students and recruiters receive HTTP 403 on all <code className="font-mono">/admin/*</code> routes.
                      </p>
                    </div>
                  </div>
                </div>
              </section>
            )}
          </main>
        </>
      ) : (
        <main className="flex-1 py-10">
          <div className="max-w-6xl mx-auto px-5 space-y-8">
            <div>
              <h1 className="text-2xl font-bold text-slate-900 mb-2">
                BuildCareer — Python Flask &amp; MySQL Architecture
              </h1>
              <p className="text-sm text-slate-600">
                Full-stack codebase located inside <code className="font-mono">/BuildCareer/</code> using Flask, SQLAlchemy ORM, PyMySQL, Flask-Login, Flask-WTF CSRF, and Jinja2 templates.
              </p>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="bg-white border border-slate-200 rounded-lg p-5">
                <div className="flex items-center gap-2 mb-3">
                  <FolderTree className="w-4 h-4 text-blue-700" />
                  <h2 className="text-base font-semibold text-slate-900">Project Folder Structure</h2>
                </div>
                <pre className="text-xs font-mono bg-slate-900 text-slate-100 p-4 rounded-md overflow-x-auto leading-relaxed">
                  {FOLDER_TREE}
                </pre>
              </div>

              <div className="bg-white border border-slate-200 rounded-lg p-5 space-y-4">
                <div className="flex items-center gap-2">
                  <Database className="w-4 h-4 text-blue-700" />
                  <h2 className="text-base font-semibold text-slate-900">MySQL Database Tables &amp; Constraints</h2>
                </div>
                <ul className="text-sm space-y-2 text-slate-700">
                  <li className="flex items-start gap-2">
                    <CheckCircle2 className="w-4 h-4 text-emerald-600 mt-0.5 shrink-0" />
                    <span><strong>users:</strong> role ENUM (student, recruiter, admin), Werkzeug password_hash, account_status</span>
                  </li>
                  <li className="flex items-start gap-2">
                    <CheckCircle2 className="w-4 h-4 text-emerald-600 mt-0.5 shrink-0" />
                    <span><strong>student_profiles &amp; recruiter_profiles:</strong> 1-to-1 user profiles linked to companies</span>
                  </li>
                  <li className="flex items-start gap-2">
                    <CheckCircle2 className="w-4 h-4 text-emerald-600 mt-0.5 shrink-0" />
                    <span><strong>jobs &amp; internships:</strong> separate modules with status, deadline, and recruiter ownership</span>
                  </li>
                  <li className="flex items-start gap-2">
                    <CheckCircle2 className="w-4 h-4 text-emerald-600 mt-0.5 shrink-0" />
                    <span><strong>applications:</strong> CHECK constraint (job OR internship) + UNIQUE constraints preventing duplicate applications</span>
                  </li>
                </ul>

                <div className="pt-3 border-t border-slate-200">
                  <div className="flex items-center gap-2 mb-2">
                    <FileText className="w-4 h-4 text-blue-700" />
                    <h3 className="text-sm font-semibold text-slate-900">Local Setup Commands</h3>
                  </div>
                  <pre className="text-xs font-mono bg-slate-900 text-slate-100 p-3 rounded-md overflow-x-auto">
{`cd BuildCareer
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # Configure MySQL credentials
flask --app app init-db
flask --app app create-admin
flask --app app seed-db  # Optional demo listings
flask --app app run --debug`}
                  </pre>
                </div>
              </div>
            </div>
          </div>
        </main>
      )}

      <footer className="bg-white border-t border-slate-200 py-5 px-5 text-xs text-slate-500">
        <div className="max-w-6xl mx-auto flex flex-wrap items-center justify-between gap-2">
          <span>BuildCareer — Online Job and Internship Portal</span>
          <span>Flask · MySQL · SQLAlchemy · Jinja2</span>
        </div>
      </footer>
    </div>
  );
}
