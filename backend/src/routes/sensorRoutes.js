
const express = require("express");
const router = express.Router();

const {
  createSensorReading,
  getSensorReadings,
} = require("../controllers/sensorController");

// Save sensor readings
router.post("/:id", createSensorReading);

// Get sensor reading history
router.get("/:id", getSensorReadings);

module.exports = router;
