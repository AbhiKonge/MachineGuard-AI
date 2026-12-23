
const pool = require("../config/db");

// Save sensor readings for a machine
const createSensorReading = async (req, res) => {
  try {
    const { id } = req.params;

    const {
      air_temperature,
      process_temperature,
      rotational_speed,
      torque,
      tool_wear,
    } = req.body;

    // Validate machine ID
    if (!/^\d+$/.test(id)) {
      return res.status(400).json({
        success: false,
        message: "Invalid machine ID",
      });
    }

    // Validate sensor values
    const readings = [
      air_temperature,
      process_temperature,
      rotational_speed,
      torque,
      tool_wear,
    ];

    if (
      readings.some(
        (value) =>
          value === undefined ||
          value === null ||
          value === "" ||
          !Number.isFinite(Number(value)) ||
          Number(value) < 0
      )
    ) {
      return res.status(400).json({
        success: false,
        message: "All five sensor values must be valid non-negative numbers",
      });
    }

    // Check whether machine exists
    const machine = await pool.query(
      "SELECT machine_id FROM machines WHERE machine_id = $1",
      [Number(id)]
    );

    if (machine.rows.length === 0) {
      return res.status(404).json({
        success: false,
        message: "Machine not found",
      });
    }

    // Insert sensor readings
    const result = await pool.query(
      `INSERT INTO sensor_readings
      (
        machine_id,
        air_temperature,
        process_temperature,
        rotational_speed,
        torque,
        tool_wear
      )
      VALUES ($1, $2, $3, $4, $5, $6)
      RETURNING *`,
      [
        Number(id),
        ...readings.map(Number),
      ]
    );

    res.status(201).json({
      success: true,
      message: "Sensor readings saved successfully",
      reading: result.rows[0],
    });

  } catch (error) {
    console.error("Sensor reading error:", error.message);

    res.status(500).json({
      success: false,
      message: "Unable to save sensor readings",
    });
  }
};

// Get sensor history for a machine
const getSensorReadings = async (req, res) => {
  try {
    const { id } = req.params;

    if (!/^\d+$/.test(id)) {
      return res.status(400).json({
        success: false,
        message: "Invalid machine ID",
      });
    }

    const result = await pool.query(
      `SELECT *
       FROM sensor_readings
       WHERE machine_id = $1
       ORDER BY recorded_at DESC`,
      [Number(id)]
    );

    res.json({
      success: true,
      count: result.rowCount,
      readings: result.rows,
    });

  } catch (error) {
    console.error("Sensor history error:", error.message);

    res.status(500).json({
      success: false,
      message: "Unable to fetch sensor readings",
    });
  }
};

module.exports = {
  createSensorReading,
  getSensorReadings,
};
