from __future__ import annotations

BUILDINGS_VALIDATOR = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["code", "name", "address", "city", "location"],
        "properties": {
            "code": {"bsonType": "string", "description": "Унікальний код будівлі"},
            "name": {"bsonType": "string"},
            "address": {"bsonType": "string"},
            "city": {"bsonType": "string"},
            "area_m2": {"bsonType": ["double", "int"], "minimum": 0},
            "location": {
                "bsonType": "object",
                "required": ["type", "coordinates"],
                "properties": {
                    "type": {"enum": ["Point"]},
                    "coordinates": {"bsonType": "array", "minItems": 2, "maxItems": 2},
                },
            },
            "created_at": {"bsonType": "date"},
        },
    }
}

DEVICES_VALIDATOR = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["serial_number", "building_code", "device_type", "unit"],
        "properties": {
            "serial_number": {"bsonType": "string"},
            "building_code": {"bsonType": "string"},
            "device_type": {"enum": ["meter", "sensor", "gateway"]},
            "unit": {"bsonType": "string"},
            "status": {"enum": ["active", "offline", "maintenance"]},
            "installed_at": {"bsonType": "date"},
        },
    }
}

MEASUREMENTS_VALIDATOR = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["device_serial", "building_code", "measured_at", "value"],
        "properties": {
            "device_serial": {"bsonType": "string"},
            "building_code": {"bsonType": "string"},
            "measured_at": {"bsonType": "date"},
            "value": {"bsonType": ["double", "int"], "minimum": 0},
            "quality_flag": {"enum": ["ok", "estimated", "invalid"]},
        },
    }
}


def create_collections(db) -> None:
    existing = set(db.list_collection_names())
    if "buildings" not in existing:
        db.create_collection("buildings", validator=BUILDINGS_VALIDATOR)
    if "devices" not in existing:
        db.create_collection("devices", validator=DEVICES_VALIDATOR)
    if "measurements" not in existing:
        db.create_collection("measurements", validator=MEASUREMENTS_VALIDATOR)

    db.buildings.create_index("code", unique=True)
    db.buildings.create_index([("location", "2dsphere")])
    db.devices.create_index("serial_number", unique=True)
    db.devices.create_index("building_code")
    db.measurements.create_index([("building_code", 1), ("measured_at", -1)])
    db.measurements.create_index("device_serial")
