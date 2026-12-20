from __future__ import annotations

import datetime as dt
import random


def seed(db) -> dict:
    db.buildings.delete_many({})
    db.devices.delete_many({})
    db.measurements.delete_many({})

    buildings = [
        {
            "code": "BLD-A",
            "name": "Корпус А",
            "address": "вул. Науки, 14",
            "city": "Харків",
            "area_m2": 1200.5,
            "location": {"type": "Point", "coordinates": [36.2323, 50.0087]},
            "created_at": dt.datetime(2026, 1, 10),
        },
        {
            "code": "BLD-B",
            "name": "Корпус Б",
            "address": "вул. Науки, 16",
            "city": "Харків",
            "area_m2": 980.0,
            "location": {"type": "Point", "coordinates": [36.2340, 50.0095]},
            "created_at": dt.datetime(2026, 1, 12),
        },
        {
            "code": "BLD-C",
            "name": "Лабораторний корпус",
            "address": "пр. Незалежності, 7",
            "city": "Харків",
            "area_m2": 1500.0,
            "location": {"type": "Point", "coordinates": [36.2280, 50.0060]},
            "created_at": dt.datetime(2026, 2, 1),
        },
    ]
    db.buildings.insert_many(buildings)

    devices = [
        {"serial_number": "MTR-A-01", "building_code": "BLD-A", "device_type": "meter", "unit": "kWh", "status": "active", "installed_at": dt.datetime(2026, 1, 15)},
        {"serial_number": "MTR-A-02", "building_code": "BLD-A", "device_type": "meter", "unit": "kWh", "status": "active", "installed_at": dt.datetime(2026, 1, 15)},
        {"serial_number": "MTR-B-01", "building_code": "BLD-B", "device_type": "meter", "unit": "kWh", "status": "active", "installed_at": dt.datetime(2026, 1, 20)},
        {"serial_number": "SNS-C-01", "building_code": "BLD-C", "device_type": "sensor", "unit": "kWh", "status": "active", "installed_at": dt.datetime(2026, 2, 5)},
        {"serial_number": "GTW-C-01", "building_code": "BLD-C", "device_type": "gateway", "unit": "kWh", "status": "maintenance", "installed_at": dt.datetime(2026, 2, 5)},
    ]
    db.devices.insert_many(devices)

    random.seed(14)
    measurements = []
    start = dt.datetime(2026, 9, 1)
    for day in range(30):
        for device in devices:
            if device["device_type"] == "gateway":
                continue
            base = 30 if device["building_code"] == "BLD-A" else 20
            for hour in (8, 12, 18):
                value = round(base + random.uniform(-5, 8) + (5 if hour == 18 else 0), 2)
                measurements.append({
                    "device_serial": device["serial_number"],
                    "building_code": device["building_code"],
                    "measured_at": start + dt.timedelta(days=day, hours=hour),
                    "value": value,
                    "quality_flag": "ok",
                })
    db.measurements.insert_many(measurements)
    return {"buildings": len(buildings), "devices": len(devices), "measurements": len(measurements)}
