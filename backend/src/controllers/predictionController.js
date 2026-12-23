
const axios = require("axios");
const pool = require("../config/db");

// Generate prediction using Python ML service
const generatePrediction = async (req, res) => {
  try {
    const {
      machine_id,
      air_temperature,
      process_temperature,
      rotational_speed,
      torque,
      tool_wear,
    } = req.body;

    // Validate machine ID
    if (!machine_id || !Number.isInteger(Number(machine_id)) || Number(machine_id) <= 0) {
      return res.status(400).json({
        success: false,
        message: "A valid machine_id is required.",
      });
    }

    // Validate sensor values
    const sensorValues = {
      air_temperature,
      process_temperature,
      rotational_speed,
      torque,
      tool_wear,
    };

    for (const [field, value] of Object.entries(sensorValues)) {
      if (
        value === undefined ||
        value === null ||
        value === "" ||
        !Number.isFinite(Number(value)) ||
        Number(value) < 0
      ) {
        return res.status(400).json({
          success: false,
          message: `${field} must be a valid non-negative number.`,
        });
      }
    }

    // Get machine details
    const machineResult = await pool.query(
      "SELECT * FROM machines WHERE machine_id = $1",
      [Number(machine_id)]
    );

    if (machineResult.rows.length === 0) {
      return res.status(404).json({
        success: false,
        message: "Machine not found.",
      });
    }

    const machine = machineResult.rows[0];

    // Call Python Flask ML service
    const mlResponse = await axios.post(
      "http://127.0.0.1:8000/predict",
      {
        machine_type: machine.machine_type,
        air_temperature: Number(air_temperature),
        process_temperature: Number(process_temperature),
        rotational_speed: Number(rotational_speed),
        torque: Number(torque),
        tool_wear: Number(tool_wear),
      },
      {
        timeout: 15000,
      }
    );

    const prediction = mlResponse.data.prediction;

    // Save sensor readings
    const readingResult = await pool.query(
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
        Number(machine_id),
        Number(air_temperature),
        Number(process_temperature),
        Number(rotational_speed),
        Number(torque),
        Number(tool_wear),
      ]
    );

    const reading = readingResult.rows[0];

    // Save prediction results
    const predictionResult = await pool.query(
      `INSERT INTO predictions
      (
        reading_id,
        failure_probability,
        risk_level,
        anomaly_score,
        anomaly_status,
        combined_condition
      )
      VALUES ($1, $2, $3, $4, $5, $6)
      RETURNING *`,
      [
        reading.reading_id,
        prediction.failure_probability,
        prediction.failure_risk,
        prediction.anomaly_score,
        prediction.anomaly_status,
        prediction.machine_condition,
      ]
    );

    return res.status(201).json({
      success: true,
      message: "Prediction generated and saved successfully.",
      machine: {
        machine_id: machine.machine_id,
        machine_code: machine.machine_code,
        machine_name: machine.machine_name,
      },
      reading,
      prediction: predictionResult.rows[0],
      result: prediction,
    });

  } catch (error) {
    console.error(
      "Prediction error:",
      error.response?.data || error.message
    );

    return res.status(500).json({
      success: false,
      message: error.code === "ECONNREFUSED"
        ? "Python ML service is unavailable. Please start Flask."
        : "Unable to generate or save prediction.",
    });
  }
};

// Get prediction history from PostgreSQL
const getPredictionHistory = async (req, res) => {
  try {
    const result = await pool.query(`
      SELECT
        p.prediction_id,
        p.reading_id,
        p.failure_probability,
        p.risk_level,
        p.anomaly_score,
        p.anomaly_status,
        p.combined_condition,
        p.created_at,

        m.machine_id,
        m.machine_code,
        m.machine_name,
        m.machine_type,

        sr.air_temperature,
        sr.process_temperature,
        sr.rotational_speed,
        sr.torque,
        sr.tool_wear,
        sr.recorded_at

      FROM predictions p

      INNER JOIN sensor_readings sr
        ON p.reading_id = sr.reading_id

      INNER JOIN machines m
        ON sr.machine_id = m.machine_id

      ORDER BY p.created_at DESC

      LIMIT 100
    `);

    return res.status(200).json({
      success: true,
      count: result.rows.length,
      history: result.rows,
    });

  } catch (error) {
    console.error("Prediction history error:", error.message);

    return res.status(500).json({
      success: false,
      message: "Unable to fetch prediction history.",
    });
  }
};

module.exports = {
  generatePrediction,
  getPredictionHistory,
};
