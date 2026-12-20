

db = db.getSiblingDB("ecopulse");

db.buildings.drop();
db.devices.drop();
db.measurements.drop();

db.createCollection("buildings", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["code", "name", "address", "city", "location"],
      properties: {
        code: { bsonType: "string" },
        name: { bsonType: "string" },
        address: { bsonType: "string" },
        city: { bsonType: "string" },
        area_m2: { bsonType: ["double", "int"], minimum: 0 },
        location: {
          bsonType: "object",
          required: ["type", "coordinates"],
          properties: {
            type: { enum: ["Point"] },
            coordinates: { bsonType: "array", minItems: 2, maxItems: 2 }
          }
        },
        created_at: { bsonType: "date" }
      }
    }
  }
});

db.createCollection("devices", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["serial_number", "building_code", "device_type", "unit"],
      properties: {
        serial_number: { bsonType: "string" },
        building_code: { bsonType: "string" },
        device_type: { enum: ["meter", "sensor", "gateway"] },
        unit: { bsonType: "string" },
        status: { enum: ["active", "offline", "maintenance"] },
        installed_at: { bsonType: "date" }
      }
    }
  }
});

db.createCollection("measurements", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["device_serial", "building_code", "measured_at", "value"],
      properties: {
        device_serial: { bsonType: "string" },
        building_code: { bsonType: "string" },
        measured_at: { bsonType: "date" },
        value: { bsonType: ["double", "int"], minimum: 0 },
        quality_flag: { enum: ["ok", "estimated", "invalid"] }
      }
    }
  }
});

db.buildings.createIndex({ code: 1 }, { unique: true });
db.buildings.createIndex({ location: "2dsphere" });
db.devices.createIndex({ serial_number: 1 }, { unique: true });
db.devices.createIndex({ building_code: 1 });
db.measurements.createIndex({ building_code: 1, measured_at: -1 });
db.measurements.createIndex({ device_serial: 1 });

print("Колекції та індекси створено.");
