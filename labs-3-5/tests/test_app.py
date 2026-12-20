import os
import unittest

os.environ["ECOPULSE_MONGO_URI"] = "mongodb://127.0.0.1:27018"
os.environ["ECOPULSE_MONGO_DB"] = "ecopulse_lab35_test"

from fastapi.testclient import TestClient

from app import app
from db import get_db
from schema import create_collections


class TestWebApp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)

    def setUp(self):
        db = get_db()
        for name in ("buildings", "devices", "measurements"):
            db[name].drop()
        create_collections(db)

    def test_health(self):
        self.assertEqual(self.client.get("/health").json()["status"], "ok")

    def test_create_and_list_building(self):
        payload = {
            "code": "BLD-T", "name": "Тестова будівля", "address": "вул. Тестова, 1",
            "city": "Харків", "area_m2": 100, "longitude": 36.23, "latitude": 50.01,
        }
        response = self.client.post("/api/buildings", json=payload)
        self.assertEqual(response.status_code, 201, response.text)
        rows = self.client.get("/api/buildings").json()
        self.assertTrue(any(item["code"] == "BLD-T" for item in rows))

    def test_duplicate_building_conflict(self):
        payload = {
            "code": "BLD-D", "name": "Дубль", "address": "Адреса", "city": "Харків",
            "area_m2": 10, "longitude": 36.23, "latitude": 50.01,
        }
        self.client.post("/api/buildings", json=payload)
        self.assertEqual(self.client.post("/api/buildings", json=payload).status_code, 409)

    def test_device_and_measurement(self):
        self.client.post("/api/buildings", json={
            "code": "BLD-M", "name": "Будівля М", "address": "Адреса М", "city": "Харків",
            "area_m2": 50, "longitude": 36.23, "latitude": 50.01,
        })
        response = self.client.post("/api/devices", json={
            "serial_number": "MTR-T-01", "building_code": "BLD-M",
            "device_type": "meter", "unit": "kWh", "status": "active",
        })
        self.assertEqual(response.status_code, 201)
        response = self.client.post("/api/measurements", json={
            "device_serial": "MTR-T-01", "building_code": "BLD-M", "value": 12.5,
        })
        self.assertEqual(response.status_code, 201)
        rows = self.client.get("/api/measurements?device_serial=MTR-T-01").json()
        self.assertEqual(rows[0]["value"], 12.5)

    def test_nearby(self):
        self.client.post("/api/buildings", json={
            "code": "BLD-N", "name": "Близька", "address": "Адреса", "city": "Харків",
            "area_m2": 50, "longitude": 36.2323, "latitude": 50.0087,
        })
        rows = self.client.get("/api/nearby?longitude=36.2323&latitude=50.0087&max_meters=500").json()
        self.assertTrue(any(item["code"] == "BLD-N" for item in rows))


if __name__ == "__main__":
    unittest.main()
