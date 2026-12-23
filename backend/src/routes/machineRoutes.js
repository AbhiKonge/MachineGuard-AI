
const express = require("express");

const router = express.Router();

const {
  createMachine,
  getAllMachines,
  getMachineById,
} = require("../controllers/machineController");

// Register machine
router.post("/", createMachine);

// Get all machines
router.get("/", getAllMachines);

// Get machine by ID
router.get("/:id", getMachineById);

module.exports = router;
