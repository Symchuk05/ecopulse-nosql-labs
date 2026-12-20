

db = db.getSiblingDB("ecopulse");

db.buildings.insertMany([
  {
    code: "BLD-A",
    name: "Корпус А",
    address: "вул. Науки, 14",
    city: "Харків",
    area_m2: 1200.5,
    location: { type: "Point", coordinates: [36.2323, 50.0087] },
    created_at: new Date()
  },
  {
    code: "BLD-B",
    name: "Корпус Б",
    address: "вул. Науки, 16",
    city: "Харків",
    area_m2: 980.0,
    location: { type: "Point", coordinates: [36.2340, 50.0095] },
    created_at: new Date()
  }
]);

db.devices.insertMany([
  { serial_number: "MTR-A-01", building_code: "BLD-A", device_type: "meter", unit: "kWh", status: "active", installed_at: new Date() },
  { serial_number: "MTR-B-01", building_code: "BLD-B", device_type: "meter", unit: "kWh", status: "active", installed_at: new Date() }
]);

db.measurements.insertMany([
  { device_serial: "MTR-A-01", building_code: "BLD-A", measured_at: new Date("2026-09-01T08:00:00Z"), value: 32.5, quality_flag: "ok" },
  { device_serial: "MTR-A-01", building_code: "BLD-A", measured_at: new Date("2026-09-01T12:00:00Z"), value: 35.1, quality_flag: "ok" },
  { device_serial: "MTR-B-01", building_code: "BLD-B", measured_at: new Date("2026-09-01T08:00:00Z"), value: 21.4, quality_flag: "ok" }
]);

db.measurements.find({ building_code: "BLD-A", value: { $gte: 30 } }, { _id: 0 })
  .sort({ value: -1 });

db.devices.updateOne(
  { serial_number: "MTR-A-01" },
  { $set: { status: "maintenance" }, $currentDate: { last_status_change: true } }
);

db.measurements.aggregate([
  { $group: { _id: "$building_code", total_kwh: { $sum: "$value" }, samples: { $sum: 1 } } },
  { $lookup: { from: "buildings", localField: "_id", foreignField: "code", as: "building" } },
  { $unwind: "$building" },
  { $project: { _id: 0, building: "$building.name", total_kwh: { $round: ["$total_kwh", 2] }, samples: 1 } },
  { $sort: { total_kwh: -1 } }
]);

db.buildings.find({
  location: {
    $near: {
      $geometry: { type: "Point", coordinates: [36.2323, 50.0087] },
      $maxDistance: 1000
    }
  }
});
