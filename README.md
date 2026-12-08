# STJIT NAVI – Smart Campus Navigation System
**College Mini-Project for S.T.J. Institute of Technology (STJIT), Ranebennur**

---

## 📌 Project Overview
**STJIT Navi** is a smart college website and campus navigation platform designed for **S.T.J. Institute of Technology (STJIT), Ranebennur, Karnataka**.

It enables students, prospective candidates, faculty, and campus visitors to:
1. **Explore the college website** (Institutional legacy, Vision, Mission, Engineering Departments, Faculty Directory, and Courses).
2. **Outside Navigation to STJIT using Google Maps** (Turn-by-turn driving & transit directions from anywhere to the STJIT PB Road Bypass campus gate).
3. **Specialized CSE Department & Laboratories Showcase** (Systems & Programming Lab, Cloud Computing Lab, Networks Lab, Project Lab, Seminar Hall, and Classrooms).
4. **Interactive AI Navigation Assistant UI** (Provides fast information on campus locations, admissions, and courses).
5. **Campus Navigation Staging Hub** (Ready for tomorrow's indoor campus blueprint and Dijkstra's shortest-path algorithm).

---

## 🛠️ Technology Stack
- **Frontend:** HTML5, CSS3, JavaScript (ES6+), Bootstrap 5, Bootstrap Icons.
- **Backend:** Python, Flask framework.
- **Database:** MySQL (with automatic local SQLite fallback for out-of-the-box zero-setup execution).
- **Navigation:**
  - *Outside Arrival:* Google Maps integration (no fake keys; uses standard URL parameters & official embed).
  - *Indoor Campus Navigation:* Database schema & staging hub ready for custom graph & Dijkstra's algorithm.
- **AI:** Interactive AI Navigation Assistant frontend with backend API (`/api/chat`).

---

## 📂 Project Structure
```text
e:\Navi p\
│
├── app.py                      # Main Flask backend application & route handlers
├── test_app.py                 # Automated unit test suite verifying all routes & DB
├── requirements.txt            # Python dependencies
├── README.md                   # Complete beginner guide & documentation
│
├── database/                   # Database files
│   ├── __init__.py
│   ├── schema.sql              # MySQL DDL schema (Tables: college_info, departments, courses, faculty, contact_inquiries, campus_locations, campus_routes)
│   ├── db_manager.py           # Database connection manager (MySQL / SQLite dual-adapter)
│   ├── seed_data.py            # Database initialization and default data seeder
│   └── stjit_navi.db           # SQLite database instance populated on startup
│
├── templates/                  # Jinja2 HTML Templates
│   ├── base.html               # Master layout with top bar, navbar, AI assistant widget & footer
│   ├── index.html              # Homepage with Hero, Stats, About summary, Navigation cards, CSE highlight
│   ├── about.html              # Detailed college history (est. 1980), VTU & AICTE affiliations, facilities
│   ├── departments.html        # Comprehensive departments overview with special CSE spotlight & 6 labs
│   ├── courses.html            # 4-Year B.E. programs, intake, duration, eligibility & admissions roadmap
│   ├── faculty.html            # Faculty directory with department filters and specialization
│   ├── contact.html            # Contact info, office hours, and database-connected enquiry form
│   ├── directions.html         # Outside arrival to STJIT via Google Maps & GPS auto-detection
│   └── explore_campus.html     # Explore Campus page with staging architecture for tomorrow's indoor map
│
└── static/                     # Static Web Assets
    ├── css/
    │   └── style.css           # Custom modern styles, animations, responsive cards, and color scheme
    ├── js/
    │   └── main.js             # Client scripts for Outside Maps, GPS detection, and AI Assistant UI
    └── images/
        ├── stjit-logo.svg      # STJIT Navi custom vector logo
        └── hero-campus.svg     # STJIT campus illustration & navigation route preview
```

---

## 🚀 How to Run the Application (Step-by-Step for Beginners)

### Step 1: Open Terminal / Command Prompt
Open PowerShell or Command Prompt inside your project folder (`e:\Navi p`).

### Step 2: (Optional) Install Dependencies
Flask is already installed. If running on another computer, install requirements:
```powershell
pip install -r requirements.txt
```

### Step 3: Run the Application
Run the Flask server using Python:
```powershell
python app.py
```

### Step 4: Open in Web Browser
Open your browser and navigate to:
```text
http://127.0.0.1:5000/
```

---

## 🗄️ MySQL Database Setup (When you are ready to connect MySQL)

The application includes a **smart database manager** (`database/db_manager.py`). 
By default, it runs with a local SQLite database so you can start developing immediately without installing or configuring MySQL right away.

To switch to **MySQL**:
1. Open your MySQL client (or phpMyAdmin in XAMPP/WAMP).
2. Run the SQL script located at:
   ```text
   database/schema.sql
   ```
3. Set your MySQL environment variables in your terminal:
   ```powershell
   $env:DB_ENGINE="mysql"
   $env:MYSQL_HOST="localhost"
   $env:MYSQL_USER="root"
   $env:MYSQL_PASSWORD="your_password"
   $env:MYSQL_DB="stjit_navi_db"
   ```
4. Install `pymysql`:
   ```powershell
   pip install pymysql
   ```
5. Run:
   ```powershell
   python database/seed_data.py
   python app.py
   ```

---

## 🧪 Testing and Verification
To run the automated verification test suite:
```powershell
python test_app.py
```
All 7 unit tests will execute and confirm:
- Database connectivity & seeding
- All 8 web pages return `HTTP 200 OK`
- Special CSE spotlight and lab details are present
- Outside Google Maps directions logic is active
- Contact form submissions record to the database
- AI assistant API responses are working
- Campus navigation staging is primed for tomorrow's Dijkstra indoor routing!
