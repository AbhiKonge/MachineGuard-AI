const machineRoutes = require("./routes/machineRoutes");
const sensorRoutes = require("./routes/sensorRoutes");
const predictionRoutes = require("./routes/predictionRoutes");

const express = require("express");
const cors = require("cors");
require("dotenv").config();

const pool = require("./config/db");

const app = express();

app.use(cors());
app.use(express.json());

// Backend test
app.get("/", (req, res) => {
  res.json({
    success: true,
    message: "MachineGuard AI Backend is running!",
  });
});

// Backend health check
app.get("/api/health", (req, res) => {
  res.json({
    success: true,
    status: "Healthy",
    service: "MachineGuard AI Backend",
  });
});

// Database connection test
app.get("/api/db-test", async (req, res) => {
  try {
    const result = await pool.query(
      "SELECT current_database() AS database, NOW() AS server_time"
    );

    res.json({
      success: true,
      message: "PostgreSQL connected successfully!",
      database: result.rows[0].database,
      serverTime: result.rows[0].server_time,
    });
  } catch (error) {
    console.error("Database error:", error.message);

    res.status(500).json({
      success: false,
      message: "Database connection failed",
    });
  }
});

// Machine API
app.use("/api/machines", machineRoutes);

// Sensor API
app.use("/api/sensors", sensorRoutes);

// Prediction API
app.use("/api/predictions", predictionRoutes);


const PORT = process.env.PORT || 5000;

app.listen(PORT, () => {
  console.log(`MachineGuard AI Backend running on port ${PORT}`);
});
