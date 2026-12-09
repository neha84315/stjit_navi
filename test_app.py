"""
STJIT Navi - Verification & Test Suite
"""
import unittest
from app import app
from database.db_manager import db_manager

class STJITNaviTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_database_connection_and_seed(self):
        college = db_manager.get_college_info()
        self.assertIsNotNone(college)
        self.assertEqual(college.get("short_name"), "STJIT")
        self.assertEqual(college.get("vtu_code"), "2ST")

        depts = db_manager.get_departments()
        dept_codes = {d["code"] for d in depts}
        self.assertTrue(len(depts) >= 6)
        self.assertIn("CSE", dept_codes)
        self.assertIn("ISE", dept_codes)
        self.assertIn("EEE", dept_codes)
        self.assertNotIn("AI_DS", dept_codes)

    def test_routes_status_codes(self):
        routes = ["/", "/about", "/admissions", "/departments", "/courses", "/faculty", "/workshops", "/placements", "/directions", "/explore", "/contact"]
        for route in routes:
            response = self.app.get(route)
            self.assertEqual(response.status_code, 200, f"Route {route} failed with status {response.status_code}")

    def test_departments_has_cse(self):
        response = self.app.get("/departments")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Department of Computer Science &amp; Engineering", response.data)
        self.assertIn(b"Information Science &amp; Engineering", response.data)
        self.assertIn(b"Electrical &amp; Electronics Engineering", response.data)
        self.assertIn(b"Systems &amp; Programming Lab", response.data)
        self.assertIn(b"CSE Seminar Hall", response.data)

    def test_outside_directions_route(self):
        response = self.app.get("/directions")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Directions to STJIT College (Google Maps)", response.data)
        self.assertIn(b"startLocationInput", response.data)

    def test_contact_submission(self):
        response = self.app.post("/contact", data={
            "name": "Test Student",
            "email": "student@stjit.ac.in",
            "phone": "9988776655",
            "subject": "CSE Department Query",
            "message": "When will indoor navigation for CSE labs be available?"
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Your inquiry has been submitted", response.data)

    def test_ai_chat_api(self):
        response = self.app.post("/api/chat", json={"message": "tell me about cse"})
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertIn("CSE Department", data.get("reply", ""))

    def test_campus_api_status(self):
        response = self.app.get("/api/campus/status")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data.get("status"), "ready_for_layout_data")
        self.assertTrue(data.get("dijkstra_active"))

    def test_indoor_dijkstra_navigation(self):
        # 1. Front Gate -> Administrative Office (First Left) & Main Lab
        res_admin = self.app.get("/api/navigate?from=GATE_ENTRANCE&to=ADMIN_OFFICE")
        self.assertEqual(res_admin.status_code, 200)
        self.assertEqual([n["location_id"] for n in res_admin.get_json()["path_nodes"]], ["GATE_ENTRANCE", "MAIN_FOYER", "ADMIN_OFFICE"])

        res_main_lab = self.app.get("/api/navigate?from=GATE_ENTRANCE&to=MAIN_LAB")
        self.assertEqual(res_main_lab.status_code, 200)
        self.assertIn("MAIN_LAB", [n["location_id"] for n in res_main_lab.get_json()["path_nodes"]])

        # 2. Principal's Cabin -> 218 Seminar Hall (passes 212 -> 210 -> 209 -> 206 -> 204 -> 203 -> 200 -> 218)
        res_sem = self.app.get("/api/navigate?from=PRINCIPAL_CABIN&to=ROOM_218")
        self.assertEqual(res_sem.status_code, 200)
        sem_nodes = [n["location_id"] for n in res_sem.get_json()["path_nodes"]]
        self.assertIn("CSE_VERT_212", sem_nodes)
        self.assertIn("CSE_LOW_209", sem_nodes)
        self.assertIn("CSE_EAST_204", sem_nodes)
        self.assertIn("CSE_TOP_200", sem_nodes)
        self.assertEqual(res_sem.get_json().get("recommended_tour"), "tour1")

        # 3. 1st Floor Room 209 -> Ground Floor Central Library (via Stairs Junction)
        res_lib = self.app.get("/api/navigate?from=ROOM_209&to=LIBRARY")
        self.assertEqual(res_lib.status_code, 200)
        lib_data = res_lib.get_json()
        self.assertTrue(lib_data.get("found"))
        self.assertEqual(lib_data.get("recommended_tour"), "tour2")
        lib_nodes = [n["location_id"] for n in lib_data["path_nodes"]]
        self.assertIn("STAIRS_JUNCTION_1F", lib_nodes)
        self.assertIn("LIBRARY_STAIRS_GF", lib_nodes)

        # 4. Explore page supports QR query params & voice guidance UI
        res_qr = self.app.get("/explore?from=ROOM_201&to=LIBRARY")
        self.assertEqual(res_qr.status_code, 200)
        self.assertIn(b"voiceToggleBtn", res_qr.data)
        self.assertIn(b"qrCheckpointUrl", res_qr.data)

    def test_seo_routes(self):
        res_verify = self.app.get("/google96bf0581726976cd.html")
        self.assertEqual(res_verify.status_code, 200)
        self.assertEqual(res_verify.data, b"google-site-verification: google96bf0581726976cd.html")

        res_robots = self.app.get("/robots.txt")
        self.assertEqual(res_robots.status_code, 200)
        self.assertIn(b"Sitemap:", res_robots.data)

        res_sitemap = self.app.get("/sitemap.xml")
        self.assertEqual(res_sitemap.status_code, 200)
        self.assertIn(b"/explore", res_sitemap.data)
        self.assertIn(b"/directions", res_sitemap.data)

if __name__ == "__main__":
    unittest.main()
