from __future__ import annotations

import datetime as dt


def list_buildings(db, city: str | None = None):
    query = {"city": city} if city else {}
    return list(db.buildings.find(query, {"_id": 0}).sort("code", 1))


def find_building(db, code: str):
    return db.buildings.find_one({"code": code}, {"_id": 0})


def devices_of_building(db, building_code: str):
    return list(
        db.devices.find({"building_code": building_code}, {"_id": 0}).sort("serial_number", 1)
    )


def measurements_of_device(db, serial_number: str, limit: int = 100):
    return list(
        db.measurements.find({"device_serial": serial_number}, {"_id": 0})
        .sort("measured_at", -1)
        .limit(limit)
    )


def filter_measurements(db, building_code: str, min_value: float, date_from: dt.datetime):
    return list(
        db.measurements.find(
            {
                "building_code": building_code,
                "value": {"$gte": min_value},
                "measured_at": {"$gte": date_from},
            },
            {"_id": 0, "device_serial": 1, "building_code": 1, "value": 1, "measured_at": 1},
        ).sort("value", -1)
    )


def mark_estimated(db, building_code: str, quality: str = "estimated") -> int:
    result = db.measurements.update_many(
        {"building_code": building_code, "quality_flag": "ok", "value": {"$lt": 0}},
        {"$set": {"quality_flag": quality}},
    )
    return result.modified_count


def update_status(db, serial_number: str, status: str) -> int:
    result = db.devices.update_one(
        {"serial_number": serial_number},
        {"$set": {"status": status}, "$currentDate": {"last_status_change": True}},
    )
    return result.modified_count


def consumption_by_building(db):
    pipeline = [
        {"$group": {
            "_id": "$building_code",
            "total_kwh": {"$sum": "$value"},
            "samples": {"$sum": 1},
            "avg_kwh": {"$avg": "$value"},
        }},
        {"$lookup": {
            "from": "buildings",
            "localField": "_id",
            "foreignField": "code",
            "as": "building",
        }},
        {"$unwind": "$building"},
        {"$project": {
            "_id": 0,
            "building_code": "$_id",
            "building_name": "$building.name",
            "total_kwh": {"$round": ["$total_kwh", 2]},
            "avg_kwh": {"$round": ["$avg_kwh", 2]},
            "samples": 1,
        }},
        {"$sort": {"total_kwh": -1}},
    ]
    return list(db.measurements.aggregate(pipeline))


def top_devices(db, limit: int = 3):
    pipeline = [
        {"$group": {"_id": "$device_serial", "total_kwh": {"$sum": "$value"}}},
        {"$sort": {"total_kwh": -1}},
        {"$limit": limit},
        {"$project": {"_id": 0, "device_serial": "$_id", "total_kwh": {"$round": ["$total_kwh", 2]}}},
    ]
    return list(db.measurements.aggregate(pipeline))


def daily_trend(db, building_code: str):
    pipeline = [
        {"$match": {"building_code": building_code}},
        {"$group": {
            "_id": {"$dateToString": {"format": "%Y-%m-%d", "date": "$measured_at"}},
            "total_kwh": {"$sum": "$value"},
        }},
        {"$sort": {"_id": 1}},
        {"$project": {"_id": 0, "date": "$_id", "total_kwh": {"$round": ["$total_kwh", 2]}}},
    ]
    return list(db.measurements.aggregate(pipeline))


def nearby_buildings(db, longitude: float, latitude: float, max_meters: int = 1000):
    return list(
        db.buildings.find(
            {
                "location": {
                    "$near": {
                        "$geometry": {"type": "Point", "coordinates": [longitude, latitude]},
                        "$maxDistance": max_meters,
                    }
                }
            },
            {"_id": 0, "code": 1, "name": 1, "location": 1},
        )
    )


def demo(db):
    return {
        "buildings": list_buildings(db),
        "building_a_devices": devices_of_building(db, "BLD-A"),
        "recent_measurements": measurements_of_device(db, "MTR-A-01", 3),
        "filtered": filter_measurements(db, "BLD-A", 35.0, dt.datetime(2026, 9, 1)),
        "consumption": consumption_by_building(db),
        "top_devices": top_devices(db),
        "trend": daily_trend(db, "BLD-A")[:7],
    }
