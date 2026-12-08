import heapq
import os
import sqlite3

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Optional PyMySQL support for full MySQL mode
try:
    import pymysql
    import pymysql.cursors
    PYMYSQL_AVAILABLE = True
except ImportError:
    PYMYSQL_AVAILABLE = False

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SQLITE_DB_PATH = os.path.join(BASE_DIR, "stjit_navi.db")

# Database Configuration (Defaults can be overridden via environment variables)
DB_CONFIG = {
    "engine": os.getenv("DB_ENGINE", "sqlite"),  # "mysql" or "sqlite"
    "host": os.getenv("MYSQL_HOST", "localhost"),
    "port": int(os.getenv("MYSQL_PORT", 3306)),
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", ""),
    "database": os.getenv("MYSQL_DB", "stjit_navi_db"),
}

class DatabaseManager:
    def __init__(self):
        self.engine = DB_CONFIG["engine"]
        if self.engine == "mysql" and not PYMYSQL_AVAILABLE:
            print("[DB INFO] PyMySQL not found in Python environment. Using SQLite fallback for now.")
            self.engine = "sqlite"

    def get_connection(self):
        """Returns a connection based on configured engine (MySQL or SQLite fallback)."""
        if self.engine == "mysql":
            try:
                conn = pymysql.connect(
                    host=DB_CONFIG["host"],
                    port=DB_CONFIG["port"],
                    user=DB_CONFIG["user"],
                    password=DB_CONFIG["password"],
                    database=DB_CONFIG["database"],
                    cursorclass=pymysql.cursors.DictCursor,
                    autocommit=True
                )
                return conn, "mysql"
            except Exception as e:
                print(f"[DB WARNING] Failed to connect to MySQL ({e}). Falling back to local SQLite.")
                # Fallback to SQLite so the app never crashes
                conn = sqlite3.connect(SQLITE_DB_PATH)
                conn.row_factory = sqlite3.Row
                return conn, "sqlite"
        else:
            conn = sqlite3.connect(SQLITE_DB_PATH)
            conn.row_factory = sqlite3.Row
            return conn, "sqlite"

    def init_db(self):
        """Initializes tables and seeds basic college information."""
        conn, engine = self.get_connection()
        cursor = conn.cursor()

        if engine == "mysql":
            # For MySQL, ensure database schema is loaded
            try:
                with open(os.path.join(BASE_DIR, "schema.sql"), "r", encoding="utf-8") as f:
                    statements = f.read().split(";")
                    for stmt in statements:
                        clean_stmt = stmt.strip()
                        if clean_stmt:
                            cursor.execute(clean_stmt)
                conn.commit()
            except Exception as e:
                print(f"[DB ERROR] MySQL init error: {e}")
        else:
            # SQLite initial setup with equivalent schema
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS college_info (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                short_name TEXT DEFAULT 'STJIT',
                tagline TEXT,
                established_year INTEGER DEFAULT 1980,
                vtu_code TEXT DEFAULT '2ST',
                address TEXT NOT NULL,
                city TEXT DEFAULT 'Ranebennur',
                district TEXT DEFAULT 'Haveri',
                state TEXT DEFAULT 'Karnataka',
                pincode TEXT DEFAULT '581115',
                latitude REAL DEFAULT 14.6186000,
                longitude REAL DEFAULT 75.6268000,
                phone TEXT,
                email TEXT,
                website TEXT DEFAULT 'http://stjit.ac.in',
                vision TEXT,
                mission TEXT
            )
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS departments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                description TEXT,
                hod_name TEXT,
                established_year INTEGER,
                icon TEXT DEFAULT 'bi-cpu',
                total_labs INTEGER DEFAULT 5,
                total_classrooms INTEGER DEFAULT 8
            )
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                department_code TEXT NOT NULL,
                course_name TEXT NOT NULL,
                degree TEXT DEFAULT 'B.E.',
                duration_years INTEGER DEFAULT 4,
                intake INTEGER DEFAULT 60,
                eligibility TEXT,
                FOREIGN KEY (department_code) REFERENCES departments(code)
            )
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS faculty (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                department_code TEXT NOT NULL,
                name TEXT NOT NULL,
                designation TEXT NOT NULL,
                qualification TEXT,
                email TEXT,
                experience_years INTEGER DEFAULT 5,
                specialization TEXT,
                FOREIGN KEY (department_code) REFERENCES departments(code)
            )
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS contact_inquiries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT,
                subject TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """)

            # Prepared placeholders for Day 2 indoor campus structure
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS campus_locations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                location_id TEXT UNIQUE NOT NULL,
                location_name TEXT NOT NULL,
                category TEXT NOT NULL,
                building TEXT DEFAULT 'Main Block',
                floor_number INTEGER DEFAULT 0,
                description TEXT,
                x_coord INTEGER DEFAULT 0,
                y_coord INTEGER DEFAULT 0
            )
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS campus_routes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_location_id TEXT NOT NULL,
                destination_location_id TEXT NOT NULL,
                distance_meters INTEGER NOT NULL,
                step_instruction TEXT,
                is_accessible INTEGER DEFAULT 1
            )
            """)
            conn.commit()

        # Seed initial data if tables are empty
        self._seed_default_data(conn, engine)
        self._seed_campus_graph(conn, engine)
        conn.close()

    def _seed_default_data(self, conn, engine):
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) as count FROM college_info")
        row = cursor.fetchone()
        count = row["count"] if isinstance(row, dict) else row[0]

        if count == 0:
            college_sql = """
            INSERT INTO college_info (
                name, short_name, tagline, established_year, vtu_code,
                address, city, district, state, pincode,
                latitude, longitude, phone, email, website, vision, mission
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """ if engine == "sqlite" else """
            INSERT INTO college_info (
                name, short_name, tagline, established_year, vtu_code,
                address, city, district, state, pincode,
                latitude, longitude, phone, email, website, vision, mission
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(college_sql, (
                "S.T.J. Institute of Technology",
                "STJIT",
                "Center for Excellence in Technical Education & Innovation",
                1980,
                "2ST",
                "PB Road, Bypass, Ranebennur, Haveri District",
                "Ranebennur",
                "Haveri",
                "Karnataka",
                "581115",
                14.6186000,
                75.6268000,
                "+91 8373 266343 / 262075",
                "principal@stjit.ac.in",
                "http://stjit.ac.in",
                "To emerge as a premier technical institution delivering industry-ready engineers imbued with innovation, human values, and leadership.",
                "To provide high-quality education through state-of-the-art infrastructure, experienced faculty, and real-world project-based learning."
            ))

            departments_data = [
                ("CSE", "Computer Science & Engineering", "The Department of Computer Science & Engineering is committed to nurturing world-class software engineers, researchers, and tech entrepreneurs with cutting-edge labs in Programming, Web Tech, and Systems.", "Dr. S. C. Hiremath", 1985, "bi-cpu-fill", 6, 8),
                ("ISE", "Information Science & Engineering", "Equipping students with software engineering, data management, cloud computing, and modern information systems skills.", "Dr. P. N. Kulkarni", 2001, "bi-diagram-3-fill", 5, 6),
                ("ECE", "Electronics & Communication Engineering", "Focusing on embedded systems, VLSI, signal processing, and communication networks.", "Dr. M. B. Anand", 1980, "bi-broadcast", 5, 6),
                ("EEE", "Electrical & Electronics Engineering", "Focusing on electrical machines, power systems, control engineering, renewable energy, and embedded electronics.", "Dr. R. B. Patil", 1980, "bi-lightning-charge-fill", 5, 6),
                ("ME", "Mechanical Engineering", "Specializing in design, robotics, thermal engineering, and advanced manufacturing practices.", "Dr. K. R. Patil", 1980, "bi-gear-wide-connected", 6, 6),
                ("CV", "Civil Engineering", "Excelling in structural analysis, environmental engineering, geoinformatics, and sustainable construction.", "Prof. V. G. Desai", 1980, "bi-building-fill-check", 4, 6),
            ]

            dept_sql = "INSERT INTO departments (code, name, description, hod_name, established_year, icon, total_labs, total_classrooms) VALUES (?, ?, ?, ?, ?, ?, ?, ?)" if engine == "sqlite" else "INSERT INTO departments (code, name, description, hod_name, established_year, icon, total_labs, total_classrooms) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"
            cursor.executemany(dept_sql, departments_data)

            courses_data = [
                ("CSE", "B.E. in Computer Science & Engineering", "B.E.", 4, 120, "Pass in 10+2 / PUC with Physics & Mathematics along with Chemistry / Bio-Tech / Computer Science with min 45% (40% for SC/ST/OBC). Valid KCET/COMEDK score."),
                ("ISE", "B.E. in Information Science & Engineering", "B.E.", 4, 60, "Pass in 10+2 / PUC with Physics, Mathematics, and Computer Science / Chemistry. Valid KCET/COMEDK score."),
                ("ECE", "B.E. in Electronics & Communication Engineering", "B.E.", 4, 60, "Pass in 10+2 / PUC with Physics and Mathematics. Valid KCET/COMEDK score."),
                ("EEE", "B.E. in Electrical & Electronics Engineering", "B.E.", 4, 60, "Pass in 10+2 / PUC with Physics and Mathematics. Valid KCET/COMEDK score."),
                ("CV", "B.E. in Civil Engineering", "B.E.", 4, 60, "Pass in 10+2 / PUC with Physics and Mathematics. Valid KCET/COMEDK score."),
                ("ME", "B.E. in Mechanical Engineering", "B.E.", 4, 60, "Pass in 10+2 / PUC with Physics and Mathematics. Valid KCET/COMEDK score.")
            ]
            course_sql = "INSERT INTO courses (department_code, course_name, degree, duration_years, intake, eligibility) VALUES (?, ?, ?, ?, ?, ?)" if engine == "sqlite" else "INSERT INTO courses (department_code, course_name, degree, duration_years, intake, eligibility) VALUES (%s, %s, %s, %s, %s, %s)"
            cursor.executemany(course_sql, courses_data)

            faculty_data = [
                ("CSE", "Dr. S. C. Hiremath", "Professor & HOD", "Ph.D., M.Tech (CSE)", "hod_cse@stjit.ac.in", 22, "Cloud Computing & Distributed Systems"),
                ("CSE", "Prof. R. M. Kulkarni", "Associate Professor", "M.Tech (CSE), (Ph.D.)", "rmk@stjit.ac.in", 15, "Algorithms & Software Systems"),
                ("CSE", "Prof. Sunitha B. M.", "Assistant Professor", "M.Tech (CSE)", "sunitha@stjit.ac.in", 10, "Web Technologies & Database Systems"),
                ("CSE", "Prof. Vinay Kumar N.", "Assistant Professor", "M.Tech (CNE)", "vinay@stjit.ac.in", 8, "Computer Networks & Cyber Security"),
                ("ISE", "Dr. P. N. Kulkarni", "Professor & HOD", "Ph.D. (Information Science)", "hod_ise@stjit.ac.in", 16, "Information Systems & Data Engineering"),
                ("ECE", "Dr. M. B. Anand", "Professor & HOD", "Ph.D., M.Tech (VLSI)", "hod_ece@stjit.ac.in", 24, "VLSI & Embedded Systems"),
                ("EEE", "Dr. R. B. Patil", "Professor & HOD", "Ph.D., M.Tech (Power Systems)", "hod_eee@stjit.ac.in", 20, "Power Systems & Electrical Machines")
            ]
            fac_sql = "INSERT INTO faculty (department_code, name, designation, qualification, email, experience_years, specialization) VALUES (?, ?, ?, ?, ?, ?, ?)" if engine == "sqlite" else "INSERT INTO faculty (department_code, name, designation, qualification, email, experience_years, specialization) VALUES (%s, %s, %s, %s, %s, %s, %s)"
            cursor.executemany(fac_sql, faculty_data)

            conn.commit()
            print("[DB INFO] Default college, department, course, and faculty information populated successfully.")

    # Read queries
    def _seed_campus_graph(self, conn, engine):
        """Seeds the exact STJIT indoor navigation graph matching the hand-drawn floorplan sketch."""
        cursor = conn.cursor()
        check_sql = (
            "SELECT COUNT(*) as count FROM campus_locations WHERE location_id = ? AND description LIKE ?"
            if engine == "sqlite"
            else "SELECT COUNT(*) as count FROM campus_locations WHERE location_id = %s AND description LIKE %s"
        )
        cursor.execute(check_sql, ("ROOM_200", "%beside Staff Room 201%"))
        row = cursor.fetchone()
        has_v4 = (row["count"] if isinstance(row, dict) else row[0]) > 0

        if has_v4:
            return

        cursor.execute("DELETE FROM campus_routes")
        cursor.execute("DELETE FROM campus_locations")

        # (location_id, location_name, category, building, floor_number, description, x_coord, y_coord)
        locations_data = [
            # Ground Floor (floor_number = 0)
            ("GATE_ENTRANCE", "Main Gate / Front Entrance", "Entrance", "Main Block", 0, "Front college entrance leading up the grand stairs into the A/T foyer.", 210, 445),
            ("LIBRARY_STAIRS_GF", "Library Stairs (Ground Floor)", "Stairs", "Main Block", 0, "Bottom landing of the library stairs on the Ground Floor.", 245, 340),
            ("LIBRARY", "Central Library", "Facility", "Main Block", 0, "STJIT Central Library on the Ground Floor.", 430, 340),

            # 1st Floor — Main Entrance Foyer & Horizontal Main Corridor
            ("MAIN_FOYER", "Entrance Foyer (Admin & T&P)", "Corridor", "Main Block", 1, "Main portico entrance: Administrative Office (A) on Left, Training & Placement (T) on Right.", 210, 315),
            ("ADMIN_OFFICE", "Administrative Office (A)", "Admin", "Main Block", 1, "First room on the Left immediately upon entering from the main entrance.", 135, 315),
            ("PLACEMENT_CELL", "Training & Placement Cell (T)", "Admin", "Main Block", 1, "First room on the Right immediately upon entering, opposite Administrative Office.", 285, 315),

            ("MAIN_JUNCTION_1F", "Main Corridor Center Split", "Corridor", "Main Block", 1, "T-junction from entrance: Left to Principal's Cabin, Straight/Right to Stairs, CSE Wing, Main Lab & Washroom.", 210, 268),
            ("PRINCIPAL_CABIN", "Principal's Cabin", "Admin", "Main Block", 1, "Located along the Left wing from the main entrance corridor.", 90, 290),

            ("STAIRS_JUNCTION_1F", "Stairs Junction (2nd Floor / Library Down)", "Stairs", "Main Block", 1, "Staircase on the north side of the main corridor (goes up to 2nd Floor / down to Ground Floor Library).", 245, 232),
            ("CSE_BRANCH_JUNCTION", "CSE Wing Turn-Off", "Corridor", "Main Block", 1, "Corridor junction turning North (Up) into the CSE Wing (212–218), or continuing Right to Main Lab & Washroom.", 355, 268),
            ("MAIN_LAB", "Main Lab", "Lab", "Main Block", 1, "Main Lab on the bottom/right side along the main horizontal corridor.", 415, 305),
            ("WASHROOM", "Washroom", "Facility", "Main Block", 1, "Washroom at the far right end of the main horizontal corridor.", 485, 268),

            # Vertical CSE Wing Spine going Up (212 -> 211 -> 210)
            ("CSE_VERT_212", "CSE Corridor (Near UPS 212)", "Corridor", "CSE Wing", 1, "Vertical CSE corridor alongside UPS Room 212.", 355, 224),
            ("ROOM_212", "212 - UPS Room", "Facility", "CSE Wing", 1, "UPS Room 212 on the Right side of the CSE entrance corridor.", 415, 224),

            ("CSE_VERT_211", "CSE Corridor (Near Hardware Lab 211)", "Corridor", "CSE Wing", 1, "Vertical CSE corridor alongside Hardware Lab 211.", 355, 182),
            ("ROOM_211", "211 - Hardware Lab", "Lab", "CSE Wing", 1, "Hardware Lab 211 on the Right side of the CSE corridor.", 415, 182),

            ("CSE_VERT_210", "CSE Corridor Turn (Near Prog Lab 210)", "Corridor", "CSE Wing", 1, "Top of the vertical corridor turning Right toward 209–206 (with Prog Lab 210 on the Right).", 355, 140),
            ("ROOM_210", "210 - Programming Lab", "Lab", "CSE Wing", 1, "Programming Lab 210 on the Right/lower corner at the corridor turn.", 415, 152),

            # Lower Horizontal CSE Corridor going Right (209 -> 207 -> 206)
            ("CSE_LOW_209", "CSE Lower Corridor (Near Project Lab 209)", "Corridor", "CSE Wing", 1, "Lower horizontal CSE corridor beside Project Lab 209.", 495, 130),
            ("ROOM_209", "209 - Project Lab", "Lab", "CSE Wing", 1, "Project Lab 209 on the Right (bottom) side of the lower CSE corridor.", 495, 164),

            ("CSE_LOW_207", "CSE Lower Corridor (Near Class Room 207)", "Corridor", "CSE Wing", 1, "Lower horizontal CSE corridor beside Class Room 207.", 585, 130),
            ("ROOM_207", "207 - CSE Class Room", "Classroom", "CSE Wing", 1, "CSE Class Room 207 on the Right (bottom) side of the corridor.", 585, 164),

            ("CSE_LOW_206", "CSE Lower Corridor Corner (Near Class Room 206)", "Corridor", "CSE Wing", 1, "Corner turning Up (Left) toward Class Rooms 204 & 205.", 675, 130),
            ("ROOM_206", "206 - CSE Class Room", "Classroom", "CSE Wing", 1, "CSE Class Room 206 at the bottom-right turn of the corridor.", 675, 164),

            # Far-Right Vertical Turn going Up (204 -> 205)
            ("CSE_EAST_204", "CSE East Turn (Near Class Room 204)", "Corridor", "CSE Wing", 1, "Far-right corridor going up alongside Class Room 204.", 718, 102),
            ("ROOM_204", "204 - Class Room", "Classroom", "CSE Wing", 1, "Class Room 204 on the Right side of the east turn.", 765, 102),

            ("CSE_EAST_205", "CSE East Top Corner (Near Class Room 205)", "Corridor", "CSE Wing", 1, "Top-right corner turning Left into the upper CSE corridor (203–218).", 718, 66),
            ("ROOM_205", "205 - Class Room", "Classroom", "CSE Wing", 1, "Class Room 205 on the Right side near the top-right corner.", 765, 66),

            # Upper Horizontal CSE Corridor going Left (203 -> 202/201 opposite -> 200 beside 201 -> 218)
            ("CSE_TOP_203", "CSE Upper Corridor (Near Software Lab 203)", "Corridor", "CSE Wing", 1, "Upper CSE corridor alongside Software Lab 203.", 602, 69),
            ("ROOM_203", "203 - Software Lab", "Lab", "CSE Wing", 1, "Software Lab 203 on the Right (top) side next to Programming Lab 202.", 602, 32),

            ("CSE_TOP_201", "CSE Upper Corridor (Between 201 & 202)", "Corridor", "CSE Wing", 1, "Upper CSE corridor between Staff Room 201 and opposite Programming Lab 202.", 500, 69),
            ("ROOM_202", "202 - Programming Lab", "Lab", "CSE Wing", 1, "Programming Lab 202 directly opposite Staff Room 201.", 500, 32),
            ("ROOM_201", "201 - Staff Room", "Admin", "CSE Wing", 1, "Staff Room 201 on the Left (inside) side, directly opposite Programming Lab 202.", 500, 104),

            ("CSE_TOP_200", "CSE Upper Corridor (Near HOD Cabin 200)", "Corridor", "CSE Wing", 1, "Upper CSE corridor alongside HOD Cabin 200 (beside Staff Room 201).", 404, 69),
            ("ROOM_200", "200 - HOD Cabin", "Admin", "CSE Wing", 1, "HOD / Dean Cabin 200 beside Staff Room 201 on the inside wall.", 404, 104),

            ("ROOM_218", "218 - Main Seminar Hall", "Facility", "CSE Wing", 1, "Main Seminar Hall 218 at the end of the upper CSE corridor past HOD Cabin 200.", 308, 60),
        ]

        loc_sql = (
            "INSERT INTO campus_locations (location_id, location_name, category, building, floor_number, description, x_coord, y_coord) VALUES (?, ?, ?, ?, ?, ?, ?, ?)"
            if engine == "sqlite"
            else "INSERT INTO campus_locations (location_id, location_name, category, building, floor_number, description, x_coord, y_coord) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"
        )
        cursor.executemany(loc_sql, locations_data)

        # Bidirectional edges matching the exact sketch
        bidirectional_edges = [
            # Entrance & Foyer (A Left, T Right)
            ("GATE_ENTRANCE", "MAIN_FOYER", 14, "Enter from the college entrance stairs into the Main Foyer.", "Exit the Main Foyer down the front stairs to the college entrance."),
            ("MAIN_FOYER", "ADMIN_OFFICE", 5, "Turn Left immediately upon entering into the Administrative Office (A).", "Exit the Administrative Office back into the Main Foyer."),
            ("MAIN_FOYER", "PLACEMENT_CELL", 5, "Turn Right (opposite Admin Office) into the Training & Placement Cell (T).", "Exit the Training & Placement Cell back into the Main Foyer."),
            ("MAIN_FOYER", "MAIN_JUNCTION_1F", 6, "Walk straight past Admin Office (Left) and T&P Cell (Right) to the Main Corridor Split.", "Walk back toward the Main Foyer and entrance."),

            # Main Horizontal Corridor: Left -> Principal, North -> Stairs/Library, Right -> CSE Branch / Main Lab / Washroom
            ("MAIN_JUNCTION_1F", "PRINCIPAL_CABIN", 14, "Turn Left and go straight to reach the Principal's Cabin.", "Exit the Principal's Cabin and walk straight back to the Main Corridor Split."),
            ("MAIN_JUNCTION_1F", "STAIRS_JUNCTION_1F", 8, "Move slightly Right along the main corridor to the Stairs (2nd Floor / Library Down).", "Step off the Stairs back onto the main horizontal corridor."),
            ("STAIRS_JUNCTION_1F", "LIBRARY_STAIRS_GF", 14, "Go down the Library Stairs to the Ground Floor.", "Climb up the Stairs to the 1st Floor main corridor."),
            ("LIBRARY_STAIRS_GF", "LIBRARY", 12, "Walk straight from the bottom of the stairs into the Ground Floor Central Library.", "Exit the Central Library back to the Library Stairs."),

            ("MAIN_JUNCTION_1F", "CSE_BRANCH_JUNCTION", 14, "Turn Right and walk along the main corridor to the CSE Wing turn-off.", "Walk Left along the main corridor back to the Main Corridor Split."),
            ("CSE_BRANCH_JUNCTION", "MAIN_LAB", 8, "Continue past the CSE turn-off and turn Right into the Main Lab.", "Exit the Main Lab back onto the main horizontal corridor."),
            ("CSE_BRANCH_JUNCTION", "WASHROOM", 12, "Continue straight to the far right end of the main corridor for the Washroom.", "Walk back from the Washroom to the CSE Wing turn-off."),

            # CSE Wing Vertical Spine (Up from Main Corridor: 212 -> 211 -> 210)
            ("CSE_BRANCH_JUNCTION", "CSE_VERT_212", 8, "Turn Left (North) into the CSE Wing corridor.", "Walk back out to the main horizontal corridor."),
            ("CSE_VERT_212", "ROOM_212", 4, "On your Right side, enter UPS Room 212.", "Exit UPS Room 212 back into the CSE corridor."),
            ("CSE_VERT_212", "CSE_VERT_211", 7, "Walk straight ahead past UPS Room 212.", "Walk back toward UPS Room 212 and the main corridor."),
            ("CSE_VERT_211", "ROOM_211", 4, "On your Right side, enter Hardware Lab 211.", "Exit Hardware Lab 211 back into the CSE corridor."),
            ("CSE_VERT_211", "CSE_VERT_210", 7, "Walk straight ahead past Hardware Lab 211.", "Walk back toward Hardware Lab 211."),
            ("CSE_VERT_210", "ROOM_210", 4, "On your Right side at the turn, enter Programming Lab 210.", "Exit Programming Lab 210 back into the CSE corridor."),

            # Lower Horizontal CSE Corridor (Right: 209 -> 207 -> 206)
            ("CSE_VERT_210", "CSE_LOW_209", 10, "Turn Right into the lower CSE corridor.", "Walk Left back to the vertical CSE corridor near Room 210."),
            ("CSE_LOW_209", "ROOM_209", 4, "On your Right (bottom) side, enter Project Lab 209.", "Exit Project Lab 209 into the lower CSE corridor."),
            ("CSE_LOW_209", "CSE_LOW_207", 9, "Continue straight past Project Lab 209.", "Walk back past Project Lab 209."),
            ("CSE_LOW_207", "ROOM_207", 4, "On your Right side, enter CSE Class Room 207.", "Exit Class Room 207 into the corridor."),
            ("CSE_LOW_207", "CSE_LOW_206", 9, "Continue straight to the bottom-right corner near Class Room 206.", "Walk back toward Class Room 207."),
            ("CSE_LOW_206", "ROOM_206", 4, "On your Right side at the corner, enter CSE Class Room 206.", "Exit Class Room 206 into the corridor."),

            # East Vertical Turn (Up: 204 -> 205)
            ("CSE_LOW_206", "CSE_EAST_204", 7, "Turn Left (Up) onto the east turn of the CSE corridor.", "Walk down to the corner near Class Room 206."),
            ("CSE_EAST_204", "ROOM_204", 4, "On your Right side, enter Class Room 204.", "Exit Class Room 204 into the east corridor."),
            ("CSE_EAST_204", "CSE_EAST_205", 6, "Continue straight up past Class Room 204.", "Walk back down past Class Room 204."),
            ("CSE_EAST_205", "ROOM_205", 4, "On your Right side at the top-right corner, enter Class Room 205.", "Exit Class Room 205 into the corridor."),

            # Upper Horizontal CSE Corridor (Left: 203 -> 202 opposite 201 -> 200 beside 201 -> 218)
            ("CSE_EAST_205", "CSE_TOP_203", 8, "Turn Left into the upper CSE corridor.", "Walk back Right to the top-right corner near Class Room 205."),
            ("CSE_TOP_203", "ROOM_203", 4, "On your Right (top) side, enter Software Lab 203.", "Exit Software Lab 203 into the upper CSE corridor."),
            ("CSE_TOP_203", "CSE_TOP_201", 8, "Continue straight along the upper CSE corridor past Software Lab 203.", "Walk back past Software Lab 203."),
            ("CSE_TOP_201", "ROOM_202", 4, "On your Right (top) side, directly opposite Staff Room 201, enter Programming Lab 202.", "Exit Programming Lab 202 into the upper CSE corridor."),
            ("CSE_TOP_201", "ROOM_201", 4, "On your Left (inside) side, opposite Programming Lab 202, enter Staff Room 201.", "Exit Staff Room 201 into the upper CSE corridor."),
            ("CSE_TOP_201", "CSE_TOP_200", 8, "Continue straight past Staff Room 201 & Programming Lab 202.", "Walk back past HOD Cabin 200 toward Staff Room 201."),
            ("CSE_TOP_200", "ROOM_200", 4, "On your Left (inside) side, right beside Staff Room 201, enter HOD Cabin 200.", "Exit HOD Cabin 200 into the upper CSE corridor."),
            ("CSE_TOP_200", "ROOM_218", 8, "Continue to the end of the upper corridor into Main Seminar Hall 218.", "Exit Main Seminar Hall 218 into the upper CSE corridor."),
        ]

        routes_data = []
        for a, b, dist, fwd_inst, rev_inst in bidirectional_edges:
            routes_data.append((a, b, dist, fwd_inst, 1))
            routes_data.append((b, a, dist, rev_inst, 1))

        route_sql = (
            "INSERT INTO campus_routes (source_location_id, destination_location_id, distance_meters, step_instruction, is_accessible) VALUES (?, ?, ?, ?, ?)"
            if engine == "sqlite"
            else "INSERT INTO campus_routes (source_location_id, destination_location_id, distance_meters, step_instruction, is_accessible) VALUES (%s, %s, %s, %s, %s)"
        )
        cursor.executemany(route_sql, routes_data)
        conn.commit()
        print("[DB INFO] Indoor campus graph v3 (hand-drawn floorplan) seeded successfully.")

    def get_college_info(self):
        conn, engine = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM college_info LIMIT 1")
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else {}

    def get_departments(self):
        conn, engine = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM departments ORDER BY code ASC")
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def get_department_by_code(self, code):
        conn, engine = self.get_connection()
        cursor = conn.cursor()
        sql = "SELECT * FROM departments WHERE code = ?" if engine == "sqlite" else "SELECT * FROM departments WHERE code = %s"
        cursor.execute(sql, (code,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    def get_courses(self, dept_code=None):
        conn, engine = self.get_connection()
        cursor = conn.cursor()
        if dept_code:
            sql = "SELECT * FROM courses WHERE department_code = ?" if engine == "sqlite" else "SELECT * FROM courses WHERE department_code = %s"
            cursor.execute(sql, (dept_code,))
        else:
            cursor.execute("SELECT c.*, d.name as department_name FROM courses c JOIN departments d ON c.department_code = d.code")
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def get_faculty(self, dept_code=None):
        conn, engine = self.get_connection()
        cursor = conn.cursor()
        if dept_code:
            sql = "SELECT * FROM faculty WHERE department_code = ?" if engine == "sqlite" else "SELECT * FROM faculty WHERE department_code = %s"
            cursor.execute(sql, (dept_code,))
        else:
            cursor.execute("SELECT f.*, d.name as department_name FROM faculty f JOIN departments d ON f.department_code = d.code ORDER BY f.department_code, f.experience_years DESC")
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def save_contact_inquiry(self, name, email, phone, subject, message):
        conn, engine = self.get_connection()
        cursor = conn.cursor()
        sql = "INSERT INTO contact_inquiries (name, email, phone, subject, message) VALUES (?, ?, ?, ?, ?)" if engine == "sqlite" else "INSERT INTO contact_inquiries (name, email, phone, subject, message) VALUES (%s, %s, %s, %s, %s)"
        cursor.execute(sql, (name, email, phone, subject, message))
        conn.commit()
        conn.close()
        return True

    def get_stats(self):
        conn, engine = self.get_connection()
        cursor = conn.cursor()
        stats = {}
        for table in ["departments", "courses", "faculty"]:
            cursor.execute(f"SELECT COUNT(*) as cnt FROM {table}")
            row = cursor.fetchone()
            stats[table] = row["cnt"] if isinstance(row, dict) else row[0]
        conn.close()
        return stats

    def get_campus_locations(self):
        """Returns all indoor campus locations ordered by floor and name."""
        conn, engine = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM campus_locations ORDER BY floor_number ASC, location_id ASC")
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def get_campus_routes(self):
        """Returns all indoor campus graph edges."""
        conn, engine = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM campus_routes")
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def find_shortest_path(self, source_id, destination_id):
        """Computes the shortest indoor path using Dijkstra's algorithm."""
        locations = {loc["location_id"]: loc for loc in self.get_campus_locations()}
        if source_id not in locations or destination_id not in locations:
            return {"found": False, "error": "Invalid source or destination location ID."}

        if source_id == destination_id:
            node = locations[source_id]
            return {
                "found": True,
                "source": node,
                "destination": node,
                "total_distance_meters": 0,
                "estimated_walk_seconds": 0,
                "floor_changes": 0,
                "recommended_tour": "tour2" if source_id in ("LIBRARY", "LIBRARY_STAIRS_GF", "LIBRARY_STAIRS_1F") else "tour1",
                "path_nodes": [node],
                "steps": [{
                    "step_number": 1,
                    "from_id": source_id,
                    "to_id": destination_id,
                    "from_name": node["location_name"],
                    "to_name": node["location_name"],
                    "distance_meters": 0,
                    "instruction": f"You are already at {node['location_name']}.",
                    "floor_from": node["floor_number"],
                    "floor_to": node["floor_number"],
                    "is_stairs": False
                }]
            }

        routes = self.get_campus_routes()
        adj = {}
        for edge in routes:
            src = edge["source_location_id"]
            adj.setdefault(src, []).append(edge)

        # Dijkstra priority queue: (total_distance, current_node_id)
        dist = {source_id: 0}
        prev_edge = {}
        pq = [(0, source_id)]
        visited = set()

        while pq:
            curr_dist, u = heapq.heappop(pq)
            if u in visited:
                continue
            visited.add(u)
            if u == destination_id:
                break

            for edge in adj.get(u, []):
                v = edge["destination_location_id"]
                weight = edge["distance_meters"]
                new_dist = curr_dist + weight
                if new_dist < dist.get(v, float("inf")):
                    dist[v] = new_dist
                    prev_edge[v] = edge
                    heapq.heappush(pq, (new_dist, v))

        if destination_id not in dist:
            return {"found": False, "error": "No indoor path found between these locations."}

        # Reconstruct path
        edges_path = []
        curr = destination_id
        while curr != source_id:
            edge = prev_edge[curr]
            edges_path.append(edge)
            curr = edge["source_location_id"]
        edges_path.reverse()

        path_nodes = [locations[source_id]]
        steps = []
        floor_changes = 0
        for idx, edge in enumerate(edges_path, start=1):
            u_node = locations[edge["source_location_id"]]
            v_node = locations[edge["destination_location_id"]]
            path_nodes.append(v_node)
            is_stairs = u_node["floor_number"] != v_node["floor_number"]
            if is_stairs:
                floor_changes += 1
            steps.append({
                "step_number": idx,
                "from_id": u_node["location_id"],
                "to_id": v_node["location_id"],
                "from_name": u_node["location_name"],
                "to_name": v_node["location_name"],
                "distance_meters": edge["distance_meters"],
                "instruction": edge["step_instruction"],
                "floor_from": u_node["floor_number"],
                "floor_to": v_node["floor_number"],
                "is_stairs": is_stairs
            })

        total_distance = dist[destination_id]
        estimated_seconds = max(5, round(total_distance / 1.2) + (floor_changes * 8))
        library_ids = {"LIBRARY", "LIBRARY_STAIRS_GF", "STAIRS_JUNCTION_1F"}
        recommended_tour = "tour2" if (source_id in library_ids or destination_id in library_ids) else "tour1"

        return {
            "found": True,
            "source": locations[source_id],
            "destination": locations[destination_id],
            "total_distance_meters": total_distance,
            "estimated_walk_seconds": estimated_seconds,
            "floor_changes": floor_changes,
            "recommended_tour": recommended_tour,
            "path_nodes": path_nodes,
            "steps": steps
        }

db_manager = DatabaseManager()
