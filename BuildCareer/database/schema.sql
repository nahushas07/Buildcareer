-- BuildCareer MySQL Schema
-- Execute this script to create the database and tables manually,
-- or use `flask init-db` which runs SQLAlchemy `db.create_all()`.

CREATE DATABASE IF NOT EXISTS buildcareer_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE buildcareer_db;

CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(120) NOT NULL,
  email VARCHAR(150) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role ENUM('student', 'recruiter', 'admin') NOT NULL,
  phone VARCHAR(25) NULL,
  account_status ENUM('active', 'inactive') NOT NULL DEFAULT 'active',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_users_role (role)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS companies (
  id INT AUTO_INCREMENT PRIMARY KEY,
  company_name VARCHAR(180) NOT NULL,
  description TEXT NULL,
  website VARCHAR(255) NULL,
  location VARCHAR(150) NULL,
  contact_email VARCHAR(150) NULL,
  is_demo TINYINT(1) NOT NULL DEFAULT 0,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_companies_name (company_name)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS student_profiles (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL UNIQUE,
  college VARCHAR(180) NULL,
  degree VARCHAR(100) NULL,
  branch VARCHAR(100) NULL,
  graduation_year INT NULL,
  skills TEXT NULL,
  resume_path VARCHAR(255) NULL,
  profile_summary TEXT NULL,
  CONSTRAINT fk_student_user FOREIGN KEY (user_id)
    REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS recruiter_profiles (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL UNIQUE,
  company_id INT NOT NULL,
  designation VARCHAR(120) NULL,
  CONSTRAINT fk_recruiter_user FOREIGN KEY (user_id)
    REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT fk_recruiter_company FOREIGN KEY (company_id)
    REFERENCES companies(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS jobs (
  id INT AUTO_INCREMENT PRIMARY KEY,
  recruiter_id INT NOT NULL,
  company_id INT NOT NULL,
  title VARCHAR(160) NOT NULL,
  category VARCHAR(100) NOT NULL DEFAULT 'Software Development',
  description TEXT NOT NULL,
  responsibilities TEXT NOT NULL,
  qualifications TEXT NOT NULL,
  skills VARCHAR(300) NOT NULL,
  location VARCHAR(150) NOT NULL,
  employment_type VARCHAR(60) NOT NULL DEFAULT 'Full-time',
  salary VARCHAR(100) NULL,
  experience VARCHAR(100) NOT NULL DEFAULT '0-2 Years',
  deadline DATE NULL,
  status ENUM('active', 'closed') NOT NULL DEFAULT 'active',
  is_demo TINYINT(1) NOT NULL DEFAULT 0,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_jobs_title (title),
  INDEX idx_jobs_category (category),
  INDEX idx_jobs_location (location),
  INDEX idx_jobs_status (status),
  CONSTRAINT fk_jobs_recruiter FOREIGN KEY (recruiter_id)
    REFERENCES recruiter_profiles(id) ON DELETE CASCADE,
  CONSTRAINT fk_jobs_company FOREIGN KEY (company_id)
    REFERENCES companies(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS internships (
  id INT AUTO_INCREMENT PRIMARY KEY,
  recruiter_id INT NOT NULL,
  company_id INT NOT NULL,
  title VARCHAR(160) NOT NULL,
  category VARCHAR(100) NOT NULL DEFAULT 'Web Development',
  description TEXT NOT NULL,
  responsibilities TEXT NOT NULL,
  skills VARCHAR(300) NOT NULL,
  location VARCHAR(150) NOT NULL,
  duration VARCHAR(80) NOT NULL,
  stipend VARCHAR(100) NULL,
  work_mode ENUM('Remote', 'Onsite', 'Hybrid') NOT NULL DEFAULT 'Onsite',
  eligibility TEXT NOT NULL,
  deadline DATE NULL,
  status ENUM('active', 'closed') NOT NULL DEFAULT 'active',
  is_demo TINYINT(1) NOT NULL DEFAULT 0,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_internships_title (title),
  INDEX idx_internships_category (category),
  INDEX idx_internships_location (location),
  INDEX idx_internships_status (status),
  CONSTRAINT fk_internships_recruiter FOREIGN KEY (recruiter_id)
    REFERENCES recruiter_profiles(id) ON DELETE CASCADE,
  CONSTRAINT fk_internships_company FOREIGN KEY (company_id)
    REFERENCES companies(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS applications (
  id INT AUTO_INCREMENT PRIMARY KEY,
  student_id INT NOT NULL,
  job_id INT NULL,
  internship_id INT NULL,
  resume_path VARCHAR(255) NOT NULL,
  cover_letter TEXT NULL,
  application_status ENUM('Pending', 'Under Review', 'Shortlisted', 'Rejected', 'Selected')
    NOT NULL DEFAULT 'Pending',
  recruiter_notes TEXT NULL,
  applied_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_applications_status (application_status),
  CONSTRAINT fk_app_student FOREIGN KEY (student_id)
    REFERENCES student_profiles(id) ON DELETE CASCADE,
  CONSTRAINT fk_app_job FOREIGN KEY (job_id)
    REFERENCES jobs(id) ON DELETE CASCADE,
  CONSTRAINT fk_app_internship FOREIGN KEY (internship_id)
    REFERENCES internships(id) ON DELETE CASCADE,
  CONSTRAINT ck_application_single_target CHECK (
    (job_id IS NOT NULL AND internship_id IS NULL) OR
    (job_id IS NULL AND internship_id IS NOT NULL)
  ),
  CONSTRAINT uq_application_student_job UNIQUE (student_id, job_id),
  CONSTRAINT uq_application_student_internship UNIQUE (student_id, internship_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS contact_messages (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  email VARCHAR(150) NOT NULL,
  subject VARCHAR(180) NOT NULL,
  message TEXT NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;
