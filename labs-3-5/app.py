from __future__ import annotations

import datetime as dt
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from db import get_db
from queries import (
    consumption_by_building,
    daily_trend,
    devices_of_building,
    list_buildings,
    measurements_of_device,
    nearby_buildings,
    top_devices,
)
from schema import create_collections
from seed_data import seed

WEB = Path(__file__).parent / "web"

app = FastAPI(title="EcoPulse NoSQL Lab 3-5", version="1.0.0")
create_collections(get_db())


class BuildingIn(BaseModel):
    code: str = Field(min_length=2, max_length=32)
    name: str = Field(min_length=2, max_length=120)
    address: str = Field(min_length=3, max_length=200)
    city: str = "Харків"
    area_m2: float = Field(default=0.0, ge=0)
    longitude: float
    latitude: float


class DeviceIn(BaseModel):
    serial_number: str = Field(min_length=2, max_length=64)
    building_code: str
    device_type: str = "meter"
    unit: str = "kWh"
    status: str = "active"


class MeasurementIn(BaseModel):
    device_serial: str
    building_code: str
    value: float = Field(ge=0)
    measured_at: Optional[dt.datetime] = None
    quality_flag: str = "ok"


@app.get("/api/buildings")
def api_buildings():
    return list_buildings(get_db())


@app.post("/api/buildings", status_code=201)
def create_building(payload: BuildingIn):
    db = get_db()
    if db.buildings.find_one({"code": payload.code}):
        raise HTTPException(status_code=409, detail="Будівля з таким кодом уже існує")
    doc = payload.model_dump()
    doc["location"] = {"type": "Point", "coordinates": [doc.pop("longitude"), doc.pop("latitude")]}
    doc["created_at"] = dt.datetime.utcnow()
    db.buildings.insert_one(doc)
    return {"ok": True, "code": payload.code}


@app.put("/api/buildings/{code}")
def update_building(code: str, payload: BuildingIn):
    db = get_db()
    doc = payload.model_dump()
    doc["location"] = {"type": "Point", "coordinates": [doc.pop("longitude"), doc.pop("latitude")]}
    result = db.buildings.update_one({"code": code}, {"$set": doc})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Будівлю не знайдено")
    return {"ok": True, "modified": result.modified_count}


@app.delete("/api/buildings/{code}", status_code=204)
def delete_building(code: str):
    db = get_db()
    db.buildings.delete_one({"code": code})
    db.devices.delete_many({"building_code": code})
    db.measurements.delete_many({"building_code": code})


@app.get("/api/devices")
def api_devices(building_code: str | None = None):
    db = get_db()
    query = {"building_code": building_code} if building_code else {}
    return list(db.devices.find(query, {"_id": 0}).sort("serial_number", 1))


@app.post("/api/devices", status_code=201)
def create_device(payload: DeviceIn):
    db = get_db()
    if db.devices.find_one({"serial_number": payload.serial_number}):
        raise HTTPException(status_code=409, detail="Пристрій уже існує")
    doc = payload.model_dump()
    doc["installed_at"] = dt.datetime.utcnow()
    db.devices.insert_one(doc)
    return {"ok": True}


@app.delete("/api/devices/{serial}", status_code=204)
def delete_device(serial: str):
    db = get_db()
    db.devices.delete_one({"serial_number": serial})
    db.measurements.delete_many({"device_serial": serial})


@app.get("/api/measurements")
def api_measurements(device_serial: str | None = None, limit: int = 100):
    db = get_db()
    if device_serial:
        return measurements_of_device(db, device_serial, limit)
    return list(
        db.measurements.find({}, {"_id": 0}).sort("measured_at", -1).limit(limit)
    )


@app.post("/api/measurements", status_code=201)
def create_measurement(payload: MeasurementIn):
    db = get_db()
    doc = payload.model_dump()
    doc["measured_at"] = doc.get("measured_at") or dt.datetime.utcnow()
    db.measurements.insert_one(doc)
    return {"ok": True}


@app.get("/api/nearby")
def api_nearby(longitude: float, latitude: float, max_meters: int = 1000):
    return nearby_buildings(get_db(), longitude, latitude, max_meters)


@app.get("/api/report/consumption")
def api_consumption():
    return consumption_by_building(get_db())


@app.get("/api/report/top")
def api_top(limit: int = 5):
    return top_devices(get_db(), limit)


@app.get("/api/report/trend/{code}")
def api_trend(code: str):
    return daily_trend(get_db(), code)


@app.post("/api/seed")
def api_seed():
    return seed(get_db())


@app.get("/health")
def health():
    return {"status": "ok"}


app.mount("/static", StaticFiles(directory=WEB), name="static")


@app.get("/")
def index():
    return FileResponse(WEB / "index.html")
