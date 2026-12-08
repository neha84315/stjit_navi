-- ===============================================================
-- STJIT NAVI: Smart Campus Navigation System
-- Database Schema for MySQL
-- Target College: S.T.J. Institute of Technology (STJIT), Ranebennur
-- ===============================================================

CREATE DATABASE IF NOT EXISTS stjit_navi_db;
USE stjit_navi_db;

-- 1. College Information Table
CREATE TABLE IF NOT EXISTS college_info (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    short_name VARCHAR(50) DEFAULT 'STJIT',
    tagline VARCHAR(255),
    established_year INT DEFAULT 1980,
    vtu_code VARCHAR(50) DEFAULT '2ST',
    address TEXT NOT NULL,
    city VARCHAR(100) DEFAULT 'Ranebennur',
    district VARCHAR(100) DEFAULT 'Haveri',
    state VARCHAR(100) DEFAULT 'Karnataka',
    pincode VARCHAR(20) DEFAULT '581115',
    latitude DECIMAL(10, 7) DEFAULT 14.6186000,
    longitude DECIMAL(10, 7) DEFAULT 75.6268000,
    phone VARCHAR(50),
    email VARCHAR(100),
    website VARCHAR(255) DEFAULT 'http://stjit.ac.in',
    vision TEXT,
    mission TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Departments Table
CREATE TABLE IF NOT EXISTS departments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    code VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(150) NOT NULL,
    description TEXT,
    hod_name VARCHAR(150),
    established_year INT,
    icon VARCHAR(50) DEFAULT 'bi-cpu',
    total_labs INT DEFAULT 5,
    total_classrooms INT DEFAULT 8,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. Academic Courses Table
CREATE TABLE IF NOT EXISTS courses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    department_code VARCHAR(20) NOT NULL,
    course_name VARCHAR(150) NOT NULL,
    degree VARCHAR(50) DEFAULT 'B.E.',
    duration_years INT DEFAULT 4,
    intake INT DEFAULT 60,
    eligibility TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (department_code) REFERENCES departments(code) ON DELETE CASCADE
);

-- 4. Faculty Table
CREATE TABLE IF NOT EXISTS faculty (
    id INT AUTO_INCREMENT PRIMARY KEY,
    department_code VARCHAR(20) NOT NULL,
    name VARCHAR(150) NOT NULL,
    designation VARCHAR(100) NOT NULL,
    qualification VARCHAR(100),
    email VARCHAR(100),
    experience_years INT DEFAULT 5,
    specialization VARCHAR(200),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (department_code) REFERENCES departments(code) ON DELETE CASCADE
);

-- 5. Contact Inquiries Table
CREATE TABLE IF NOT EXISTS contact_inquiries (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    email VARCHAR(100) NOT NULL,
    phone VARCHAR(30),
    subject VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    status VARCHAR(50) DEFAULT 'New',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ===============================================================
-- FUTURE INTEGRATION (Day 2 Scope - Campus Navigation & Dijkstra)
-- Prepared tables ready for tomorrow's indoor campus structure
-- ===============================================================

CREATE TABLE IF NOT EXISTS campus_locations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    location_id VARCHAR(50) UNIQUE NOT NULL,
    location_name VARCHAR(150) NOT NULL,
    category VARCHAR(50) NOT NULL, -- e.g. Entrance, Department, Lab, Classroom, Admin, Facility
    building VARCHAR(100) DEFAULT 'Main Block',
    floor_number INT DEFAULT 0, -- 0 = Ground Floor, 1 = First Floor, etc.
    description TEXT,
    x_coord INT DEFAULT 0,
    y_coord INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS campus_routes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    source_location_id VARCHAR(50) NOT NULL,
    destination_location_id VARCHAR(50) NOT NULL,
    distance_meters INT NOT NULL,
    step_instruction TEXT,
    is_accessible BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (source_location_id) REFERENCES campus_locations(location_id) ON DELETE CASCADE,
    FOREIGN KEY (destination_location_id) REFERENCES campus_locations(location_id) ON DELETE CASCADE
);
