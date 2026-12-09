"""
==============================================================================
STJIT NAVI – Smart Campus Navigation System
College Mini-Project Backend Application
Target College: S.T.J. Institute of Technology (STJIT), Ranebennur
==============================================================================
"""

import os
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, Response
from database.db_manager import db_manager

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "stjit-navi-secret-key-2026")

# Automatically initialize database tables and seed basic college information
with app.app_context():
    try:
        db_manager.init_db()
        print("[SERVER INFO] STJIT Navi database initialized successfully.")
    except Exception as e:
        print(f"[SERVER WARNING] Database initialization error: {e}")

# ----------------------------------------------------------------------------
# 1. Homepage Route
# ----------------------------------------------------------------------------
@app.route("/")
def index():
    college = db_manager.get_college_info()
    departments = db_manager.get_departments()
    stats = db_manager.get_stats()
    return render_template(
        "index.html",
        college=college,
        departments=departments,
        stats=stats,
        active_page="home"
    )

# ----------------------------------------------------------------------------
# 2. About College Route
# ----------------------------------------------------------------------------
@app.route("/about")
def about():
    college = db_manager.get_college_info()
    return render_template(
        "about.html",
        college=college,
        active_page="about"
    )

# ----------------------------------------------------------------------------
# 3. Admissions Route
# ----------------------------------------------------------------------------
@app.route("/admissions")
def admissions():
    college = db_manager.get_college_info()
    return render_template(
        "admissions.html",
        college=college,
        active_page="admissions"
    )

# ----------------------------------------------------------------------------
# 4. Departments Route (Special CSE Spotlight)
# ----------------------------------------------------------------------------
@app.route("/departments")
def departments():
    college = db_manager.get_college_info()
    dept_list = db_manager.get_departments()
    return render_template(
        "departments.html",
        college=college,
        departments=dept_list,
        active_page="departments"
    )

# ----------------------------------------------------------------------------
# 4. Academic Courses Route
# ----------------------------------------------------------------------------
@app.route("/courses")
def courses():
    college = db_manager.get_college_info()
    course_list = db_manager.get_courses()
    return render_template(
        "courses.html",
        college=college,
        courses=course_list,
        active_page="courses"
    )

# ----------------------------------------------------------------------------
# 6. Workshops & Events Route
# ----------------------------------------------------------------------------
@app.route("/workshops")
def workshops():
    college = db_manager.get_college_info()
    return render_template(
        "workshops.html",
        college=college,
        active_page="workshops"
    )

# ----------------------------------------------------------------------------
# 7. Placements Route
# ----------------------------------------------------------------------------
@app.route("/placements")
def placements():
    college = db_manager.get_college_info()
    return render_template(
        "placements.html",
        college=college,
        active_page="placements"
    )

# ----------------------------------------------------------------------------
# 8. Faculty Directory Route
# ----------------------------------------------------------------------------
@app.route("/faculty")
def faculty():
    college = db_manager.get_college_info()
    dept_filter = request.args.get("dept", "").strip()
    departments = db_manager.get_departments()
    
    if dept_filter:
        faculty_members = db_manager.get_faculty(dept_code=dept_filter)
    else:
        faculty_members = db_manager.get_faculty()

    return render_template(
        "faculty.html",
        college=college,
        departments=departments,
        faculty_members=faculty_members,
        selected_dept=dept_filter,
        active_page="faculty"
    )

# ----------------------------------------------------------------------------
# 6. Outside Directions (Google Maps) Route
# ----------------------------------------------------------------------------
@app.route("/directions")
def directions():
    college = db_manager.get_college_info()
    return render_template(
        "directions.html",
        college=college,
        active_page="directions"
    )

# ----------------------------------------------------------------------------
# 7. Explore Campus Route (Interactive Indoor Navigation + Video Walkthrough)
# ----------------------------------------------------------------------------
@app.route("/explore")
def explore_campus():
    college = db_manager.get_college_info()
    departments = db_manager.get_departments()
    campus_locations = db_manager.get_campus_locations()
    campus_routes = db_manager.get_campus_routes()
    return render_template(
        "explore_campus.html",
        college=college,
        departments=departments,
        campus_locations=campus_locations,
        campus_routes=campus_routes,
        active_page="explore"
    )

# ----------------------------------------------------------------------------
# 8. Contact & Enquiry Route
# ----------------------------------------------------------------------------
@app.route("/contact", methods=["GET", "POST"])
def contact():
    college = db_manager.get_college_info()
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()

        if name and email and message:
            try:
                db_manager.save_contact_inquiry(name, email, phone, subject, message)
                flash("Thank you! Your inquiry has been submitted to STJIT office successfully.", "success")
            except Exception as e:
                flash(f"Error saving inquiry: {e}", "danger")
            return redirect(url_for("contact"))
        else:
            flash("Please fill in all required fields.", "warning")

    return render_template(
        "contact.html",
        college=college,
        active_page="contact"
    )

# ----------------------------------------------------------------------------
# 9. AI Assistant API Endpoint (Backend response generator for questions)
# ----------------------------------------------------------------------------
@app.route("/api/chat", methods=["POST"])
def api_chat():
    data = request.get_json(silent=True) or {}
    query = (data.get("message") or "").strip().lower()

    if not query:
        return jsonify({"reply": "Please type a question about STJIT."})

    if "library" in query:
        reply = "The Central Library is on the Ground Floor. From the 1st Floor CSE corridor, walk straight past the archway to the 2 Library Stairs and go down to the Ground Floor (Tour 2)."
    elif "cse" in query or "computer science" in query:
        reply = "The CSE Department is located on the 1st Floor of the Main Block (Rooms 200–218, alongside the Principal's Cabin). Climb the normal entrance stairs to reach the 1st Floor."
    elif "ise" in query or "information science" in query:
        reply = "The Information Science & Engineering (ISE) Department offers B.E. in Information Science & Engineering with labs in software engineering, databases, and cloud systems. HOD: Dr. P. N. Kulkarni."
    elif "eee" in query or "electrical" in query:
        reply = "The Electrical & Electronics Engineering (EEE) Department covers electrical machines, power systems, and control engineering with dedicated labs. HOD: Dr. R. B. Patil."
    elif "direction" in query or "reach" in query or "bus" in query or "train" in query:
        reply = "STJIT is on PB Road Bypass, Ranebennur. It is 3.5 km from the Railway Station and 2.8 km from the KSRTC Bus Stand. Use our 'Find Location' page for live Google Maps directions."
    elif "admission" in query or "eligibility" in query or "seat" in query:
        reply = "Admissions to B.E. programs are based on KCET and COMEDK scores, with eligibility being 45% aggregate in 10+2/PUC (40% for reserved categories) in Physics, Math & Chemistry/CS."
    elif "dijkstra" in query or "indoor" in query or "map" in query or "room" in query:
        reply = "Indoor Dijkstra shortest-path navigation is live on the Navigate Campus (/explore) page for the Ground Floor (Entrance & Library) and 1st Floor (Principal's Cabin & CSE Rooms 200–218)!"
    else:
        reply = f"Thank you for asking about '{query}'. You can explore our Departments, Faculty, Courses, or use Navigate Campus for indoor Dijkstra directions!"

    return jsonify({"reply": reply})

# ----------------------------------------------------------------------------
# 10. Indoor Campus Navigation API (Dijkstra Shortest-Path Engine)
# ----------------------------------------------------------------------------
@app.route("/api/navigate", methods=["GET", "POST"])
def api_navigate():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        source_id = (data.get("source") or data.get("from") or "GATE_ENTRANCE").strip()
        destination_id = (data.get("destination") or data.get("to") or "ROOM_200").strip()
    else:
        source_id = (request.args.get("from") or request.args.get("source") or "GATE_ENTRANCE").strip()
        destination_id = (request.args.get("to") or request.args.get("destination") or "ROOM_200").strip()

    result = db_manager.find_shortest_path(source_id, destination_id)
    status_code = 200 if result.get("found") else 404
    return jsonify(result), status_code

@app.route("/api/campus/status")
def campus_status():
    return jsonify({
        "status": "ready_for_layout_data",
        "system": "STJIT Navi Indoor Engine",
        "dijkstra_ready": True,
        "dijkstra_active": True,
        "locations_count": len(db_manager.get_campus_locations()),
        "active_focus": ["Main Gate Entrance", "Ground Floor Library", "1st Floor Principal Cabin", "CSE Rooms 200-218", "Seminar Hall 218"]
    })

# ----------------------------------------------------------------------------
# 11. Search Engine Indexing & Verification Routes
# ----------------------------------------------------------------------------
@app.route("/google96bf0581726976cd.html")
def google_site_verification():
    return Response("google-site-verification: google96bf0581726976cd.html", mimetype="text/html")

@app.route("/robots.txt")
def robots_txt():
    base_url = request.url_root.rstrip("/")
    lines = [
        "User-agent: *",
        "Allow: /",
        f"Sitemap: {base_url}/sitemap.xml"
    ]
    return Response("\n".join(lines), mimetype="text/plain")

@app.route("/sitemap.xml")
def sitemap_xml():
    base_url = request.url_root.rstrip("/")
    pages = [
        "/", "/about", "/admissions", "/departments", "/courses",
        "/workshops", "/placements", "/faculty", "/directions",
        "/explore", "/contact"
    ]
    urls_xml = "\n".join(
        f"  <url><loc>{base_url}{path}</loc><changefreq>weekly</changefreq></url>"
        for path in pages
    )
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls_xml}\n"
        "</urlset>"
    )
    return Response(xml, mimetype="application/xml")

# ----------------------------------------------------------------------------
# Main Application Runner
# ----------------------------------------------------------------------------
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    host = os.environ.get("FLASK_HOST", "0.0.0.0" if "PORT" in os.environ else "127.0.0.1")
    debug_mode = os.environ.get("FLASK_DEBUG", "true").lower() == "true"
    print(f"[*] Starting STJIT Navi on http://{host}:{port}")
    app.run(host=host, port=port, debug=debug_mode)
