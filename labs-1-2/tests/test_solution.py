import datetime as dt
import os
import unittest

os.environ["ECOPULSE_MONGO_URI"] = "mongodb://127.0.0.1:27018"
os.environ["ECOPULSE_MONGO_DB"] = "ecopulse_test"

from db import get_db
from queries import (
    consumption_by_building,
    daily_trend,
    devices_of_building,
    filter_measurements,
    list_buildings,
    measurements_of_device,
    nearby_buildings,
    top_devices,
    update_status,
)
from schema import create_collections
from seed_data import seed


class TestEcoPulseMongo(unittest.TestCase):
    def setUp(self):
        self.db = get_db()
        for name in ("buildings", "devices", "measurements"):
            self.db[name].drop()
        create_collections(self.db)
        self.counts = seed(self.db)

    def test_seed_counts(self):
        self.assertEqual(self.counts["buildings"], 3)
        self.assertEqual(self.counts["devices"], 5)
        self.assertGreater(self.counts["measurements"], 100)

    def test_list_and_filter_buildings(self):
        self.assertEqual(len(list_buildings(self.db)), 3)
        self.assertEqual(len(list_buildings(self.db, "Харків")), 3)
        self.assertEqual(list_buildings(self.db, "Київ"), [])

    def test_devices_of_building(self):
        devices = devices_of_building(self.db, "BLD-A")
        self.assertEqual(len(devices), 2)
        self.assertTrue(all(item["building_code"] == "BLD-A" for item in devices))

    def test_measurements_sorted_desc(self):
        rows = measurements_of_device(self.db, "MTR-A-01", 5)
        self.assertEqual(len(rows), 5)
        self.assertGreaterEqual(rows[0]["measured_at"], rows[-1]["measured_at"])

    def test_filter_measurements(self):
        rows = filter_measurements(self.db, "BLD-A", 35.0, dt.datetime(2026, 9, 1))
        self.assertTrue(all(item["value"] >= 35.0 for item in rows))
        self.assertTrue(all(item["building_code"] == "BLD-A" for item in rows))

    def test_update_status(self):
        changed = update_status(self.db, "MTR-A-01", "maintenance")
        self.assertEqual(changed, 1)
        device = self.db.devices.find_one({"serial_number": "MTR-A-01"})
        self.assertEqual(device["status"], "maintenance")

    def test_consumption_aggregation(self):
        report = consumption_by_building(self.db)
        self.assertEqual(len(report), 3)
        self.assertGreater(report[0]["total_kwh"], report[-1]["total_kwh"])

    def test_top_devices(self):
        top = top_devices(self.db, 2)
        self.assertEqual(len(top), 2)
        self.assertGreaterEqual(top[0]["total_kwh"], top[1]["total_kwh"])

    def test_daily_trend(self):
        trend = daily_trend(self.db, "BLD-A")
        self.assertEqual(len(trend), 30)
        self.assertIn("date", trend[0])

    def test_nearby_buildings(self):
        rows = nearby_buildings(self.db, 36.2323, 50.0087, 500)
        self.assertGreaterEqual(len(rows), 1)
        self.assertEqual(rows[0]["code"], "BLD-A")


if __name__ == "__main__":
    unittest.main()
