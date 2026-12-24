import unittest

from App.main import app
from App.API.incidents import valid_admin_token
from App.Core.Models import IncidentCreate, IncidentUpdate


class ApplicationSmokeTests(unittest.TestCase):
    def test_application_and_routes_load(self):
        self.assertEqual(app.title, "Smart City Twin")
        paths = {route.path for route in app.routes}
        expected = {
            "/", "/incidents", "/admin",
            "/api/incidents", "/api/predict", "/api/stream",
        }
        self.assertTrue(expected.issubset(paths))

    def test_incident_updates_require_a_long_configured_admin_token(self):
        secret = "a" * 40
        self.assertTrue(valid_admin_token(secret, secret))
        self.assertFalse(valid_admin_token("wrong", secret))
        self.assertFalse(valid_admin_token(secret, "short"))
        self.assertFalse(valid_admin_token(None, secret))

    def test_incident_models_reject_invalid_coordinates_and_extra_fields(self):
        with self.assertRaises(ValueError):
            IncidentCreate(description="pothole", lat=120, lng=88.3)
        with self.assertRaises(ValueError):
            IncidentCreate(description="pothole", lat=22.5, lng=88.3, status="resolved")
        with self.assertRaises(ValueError):
            IncidentUpdate(status="not-a-status")
        with self.assertRaises(ValueError):
            IncidentUpdate()


if __name__ == "__main__":
    unittest.main()
