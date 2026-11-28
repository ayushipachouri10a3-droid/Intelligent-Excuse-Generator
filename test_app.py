import json
import unittest
from app import create_app
from backend.database import db
from backend.models import User, GenerationHistory, Favorite

class ExcuseIQComprehensiveTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.app.config["TESTING"] = True
        cls.app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
        cls.app.config["WTF_CSRF_ENABLED"] = False
        cls.client = cls.app.test_client()

        with cls.app.app_context():
            db.create_all()

    def test_01_page_routes(self):
        """Test all frontend page routes load with HTTP 200"""
        pages = ["/", "/dashboard", "/login", "/register", "/history", "/favorites", "/admin"]
        for p in pages:
            res = self.client.get(p)
            self.assertEqual(res.status_code, 200, f"Page {p} returned status {res.status_code}")
            print(f"  ✓ GET {p} -> 200 OK")

    def test_02_generation_offline_engine(self):
        """Test generation across English, Hindi, and Hinglish with 3 variations"""
        test_cases = [
            {
                "situation": "Office / Workplace",
                "context": "My home internet fiber connection was cut during road digging",
                "tone": "Professional",
                "language": "English",
                "format_type": "Email",
                "strength": "Balanced",
                "length": "Medium"
            },
            {
                "situation": "Late Arrival",
                "context": "Metro train was halted for 35 minutes due to signal failure",
                "tone": "Polite",
                "language": "Hindi",
                "format_type": "WhatsApp Message",
                "strength": "Detailed",
                "length": "Short"
            },
            {
                "situation": "Assignment Submission",
                "context": "Laptop crashed during compile, restoring drafts from cloud",
                "tone": "Casual",
                "language": "Hinglish",
                "format_type": "Short Text Message",
                "strength": "Simple",
                "length": "Very Short"
            }
        ]

        for tc in test_cases:
            res = self.client.post("/api/generate", json=tc)
            self.assertEqual(res.status_code, 200)
            data = res.get_json()
            self.assertTrue(data.get("ok"))
            self.assertIn("variations", data)
            self.assertEqual(len(data["variations"]), 3)
            # Verify 3 variation labels
            labels = [v["label"] for v in data["variations"]]
            self.assertIn("Simple & Natural", labels)
            self.assertIn("Professional & Polite", labels)
            self.assertIn("Creative & Friendly", labels)
            print(f"  ✓ POST /api/generate ({tc['language']} - {tc['situation']}) -> 3 variations returned")

    def test_03_tone_transformer(self):
        """Test AI Tone Transformer endpoint"""
        sample_text = "I am late because my bike tire got punctured."
        res = self.client.post("/api/transform", json={"text": sample_text, "tone": "Formal"})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data.get("ok"))
        self.assertIn("transformed_text", data)
        self.assertEqual(data.get("tone"), "Formal")
        print("  ✓ POST /api/transform -> Successfully transformed tone to Formal")

    def test_04_language_translator(self):
        """Test Multi-language translator endpoint"""
        sample_en = "I sincerely apologize for the delay. Traffic was blocked due to heavy rain."
        res = self.client.post("/api/translate", json={
            "text": sample_en,
            "target_language": "Hindi",
            "source_language": "English"
        })
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data.get("ok"))
        self.assertIn("translated_text", data)
        print("  ✓ POST /api/translate (EN -> Hindi) -> Success")

    def test_05_smart_suggestions(self):
        """Test Smart Suggestions endpoint"""
        res = self.client.get("/api/suggestions/Late%20Arrival")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data.get("ok"))
        self.assertGreater(len(data["suggestions"]), 0)
        print(f"  ✓ GET /api/suggestions/Late Arrival -> {len(data['suggestions'])} presets returned")

    def test_06_user_auth_flow(self):
        """Test user registration, login, and logout"""
        import uuid
        uid = uuid.uuid4().hex[:8]
        # 1. Register
        reg_payload = {
            "username": f"user_{uid}",
            "email": f"user_{uid}@excuseiq.ai",
            "password": "Password123!"
        }
        res = self.client.post("/api/auth/register", json=reg_payload)
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data.get("ok"))
        self.assertEqual(data["user"]["username"], f"user_{uid}")
        print(f"  ✓ POST /api/auth/register -> User user_{uid} registered & logged in")

        # 2. Logout
        res = self.client.post("/api/auth/logout")
        self.assertEqual(res.status_code, 200)
        print("  ✓ POST /api/auth/logout -> Logged out")

        # 3. Login
        login_payload = {
            "email": f"user_{uid}@excuseiq.ai",
            "password": "Password123!"
        }
        res = self.client.post("/api/auth/login", json=login_payload)
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data.get("ok"))
        print("  ✓ POST /api/auth/login -> Logged in successfully")

    def test_07_favorites_crud(self):
        """Test saving, retrieving, and deleting favorites"""
        fav_payload = {
            "response_text": "I will arrive 15 minutes late due to unexpected detour.",
            "situation": "Late Arrival",
            "variation_label": "Simple & Natural",
            "tone": "Polite",
            "language": "English",
            "format_type": "WhatsApp Message"
        }
        # Add
        res = self.client.post("/api/favorites", json=fav_payload)
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        fav_id = data["favorite"]["id"]
        print(f"  ✓ POST /api/favorites -> Created favorite #{fav_id}")

        # Get
        res = self.client.get("/api/favorites")
        self.assertEqual(res.status_code, 200)
        favs = res.get_json()["favorites"]
        self.assertTrue(any(f["id"] == fav_id for f in favs))
        print(f"  ✓ GET /api/favorites -> Retrieved {len(favs)} favorites")

        # Delete
        res = self.client.delete(f"/api/favorites/{fav_id}")
        self.assertEqual(res.status_code, 200)
        print(f"  ✓ DELETE /api/favorites/{fav_id} -> Deleted successfully")

    def test_08_history_and_privacy_mode(self):
        """Test history retrieval, single deletion, and Privacy Mode clear all"""
        # Create a generation entry
        self.client.post("/api/generate", json={
            "situation": "Meeting",
            "context": "Stuck in elevator maintenance",
            "tone": "Professional"
        })

        # Check history
        res = self.client.get("/api/history")
        self.assertEqual(res.status_code, 200)
        items = res.get_json()["items"]
        self.assertGreater(len(items), 0)
        print(f"  ✓ GET /api/history -> Found {len(items)} history items")

        # Privacy mode clear
        res = self.client.post("/api/history/clear")
        self.assertEqual(res.status_code, 200)
        print("  ✓ POST /api/history/clear -> Privacy Mode activated (All history purged)")

        # Verify empty
        res = self.client.get("/api/history")
        items = res.get_json()["items"]
        self.assertEqual(len(items), 0)
        print("  ✓ Verified history count is now 0 after Privacy Mode purge")

    def test_09_download_endpoint(self):
        """Test TXT download generation"""
        res = self.client.get("/download?text=Important%20excuse%20text&situation=Office")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.mimetype, "text/plain")
        self.assertIn(b"ExcuseIQ", res.data)
        print("  ✓ GET /download -> Successfully received .txt file")

    def test_10_admin_portal(self):
        """Test admin authentication and protected dashboard stats"""
        res = self.client.post("/admin/login", json={"username": "admin", "password": "admin123"})
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.get_json().get("ok"))
        print("  ✓ POST /admin/login -> Admin unlocked")

        # View admin dashboard
        res = self.client.get("/admin")
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Platform Analytics", res.data)
        print("  ✓ GET /admin -> Admin dashboard loaded with live metrics")

if __name__ == "__main__":
    print("\n🧪 Running ExcuseIQ Comprehensive Verification Suite...\n")
    unittest.main()
