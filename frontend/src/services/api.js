
const API_BASE_URL = "http://localhost:5000";

// Check backend health
export const checkBackendHealth = async () => {
  const response = await fetch(`${API_BASE_URL}/api/health`);

  if (!response.ok) {
    throw new Error("Backend connection failed");
  }

  return response.json();
};

// Register a machine
export const registerMachine = async (machineData) => {
  const response = await fetch(`${API_BASE_URL}/api/machines`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(machineData),
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.message || "Machine registration failed");
  }

  return data;
};

// Get all machines
export const getAllMachines = async () => {
  const response = await fetch(`${API_BASE_URL}/api/machines`);

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.message || "Failed to fetch machines");
  }

  return data;
};


// Save sensor readings for a machine
export const saveSensorReading = async (machineId, sensorData) => {
  const response = await fetch(
    `${API_BASE_URL}/api/sensors/${machineId}`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(sensorData),
    }
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.message || "Failed to save sensor readings");
  }

  return data;
};

// Get sensor reading history
export const getSensorReadings = async (machineId) => {
  const response = await fetch(
    `${API_BASE_URL}/api/sensors/${machineId}`
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.message || "Failed to fetch sensor readings");
  }

  return data;
};


export const generatePrediction = async (predictionData) => {
  const response = await fetch(
    `${API_BASE_URL}/api/predictions`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(predictionData),
    }
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(
      data.message || "Failed to generate prediction"
    );
  }

  return data;
};

// Get prediction history
export const getPredictionHistory = async () => {
  const response = await fetch(
    `${API_BASE_URL}/api/predictions/history`
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(
      data.message || "Failed to fetch prediction history"
    );
  }

  return data;
};