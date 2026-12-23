
const pool = require("../config/db");

// Register a new machine
const createMachine = async (req, res) => {
  try {
    const { machine_code, machine_name, machine_type } = req.body;

    if (!machine_code || !machine_type) {
      return res.status(400).json({
        success: false,
        message: "Machine code and type are required",
      });
    }

    if (!["L", "M", "H"].includes(machine_type)) {
      return res.status(400).json({
        success: false,
        message: "Machine type must be L, M, or H",
      });
    }

    const result = await pool.query(
      `INSERT INTO machines (machine_code, machine_name, machine_type)
       VALUES ($1, $2, $3)
       RETURNING *`,
      [machine_code, machine_name || null, machine_type]
    );

    res.status(201).json({
      success: true,
      message: "Machine registered successfully",
      machine: result.rows[0],
    });
  } catch (error) {
    if (error.code === "23505") {
      return res.status(409).json({
        success: false,
        message: "Machine code already exists",
      });
    }

    console.error(error.message);
    res.status(500).json({
      success: false,
      message: "Server error",
    });
  }
};

// Get all machines
const getAllMachines = async (req, res) => {
  try {
    const result = await pool.query(
      "SELECT * FROM machines ORDER BY machine_id ASC"
    );

    res.json({
      success: true,
      count: result.rowCount,
      machines: result.rows,
    });
  } catch (error) {
    console.error(error.message);
    res.status(500).json({
      success: false,
      message: "Server error",
    });
  }
};

// Get machine by ID
const getMachineById = async (req, res) => {
  try {
    const { id } = req.params;

    if (!/^\d+$/.test(id)) {
      return res.status(400).json({
        success: false,
        message: "Invalid machine ID",
      });
    }

    const result = await pool.query(
      "SELECT * FROM machines WHERE machine_id = $1",
      [Number(id)]
    );

    if (result.rows.length === 0) {
      return res.status(404).json({
        success: false,
        message: "Machine not found",
      });
    }

    res.json({
      success: true,
      machine: result.rows[0],
    });
  } catch (error) {
    console.error(error.message);
    res.status(500).json({
      success: false,
      message: "Server error",
    });
  }
};

module.exports = {
  createMachine,
  getAllMachines,
  getMachineById,
};
