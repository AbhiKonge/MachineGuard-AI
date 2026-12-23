const express = require("express");
const router = express.Router();

const {
  generatePrediction,
  getPredictionHistory,
} = require("../controllers/predictionController");

// Generate a new prediction
router.post("/", generatePrediction);

// Get saved prediction history
router.get("/history", getPredictionHistory);

module.exports = router;