# MachineGuard AI – Intelligent Predictive Maintenance System

MachineGuard AI is an AI-powered predictive maintenance system designed to monitor industrial machines, predict potential failures, detect unusual machine behavior, and help users identify machines that may require inspection.

The application combines Machine Learning, a React dashboard, Node.js backend services, and PostgreSQL database integration.

## Project Objectives

- Monitor industrial machine sensor readings.
- Predict potential machine failures using Machine Learning.
- Detect abnormal sensor patterns using anomaly detection.
- Display machine condition and risk levels.
- Store sensor readings and prediction history.
- Provide a centralized dashboard for machine monitoring.

## Key Features

- **Machine Monitoring:** Register machines and submit sensor readings.
- **Failure Prediction:** Predict failure probability using a Random Forest model.
- **Anomaly Detection:** Identify unusual sensor patterns using Local Outlier Factor (LOF).
- **Combined Assessment:** Combine failure risk and anomaly results to assess machine condition.
- **Dashboard:** View machine statistics, risk distribution, and recent activity.
- **Predictions:** View the latest machine prediction results.
- **Prediction History:** Retrieve previously generated predictions from PostgreSQL.
- **Input Validation:** Validate sensor inputs before generating predictions.

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React, Vite, Tailwind CSS |
| Backend | Node.js, Express.js |
| Machine Learning | Python, Scikit-learn |
| ML API | Flask |
| Database | PostgreSQL |
| Data Processing | Pandas, NumPy |
| Data Visualization | Matplotlib, Seaborn |

## Machine Learning Methodology

MachineGuard AI uses a two-level predictive maintenance approach.

### Level 1: Machine Failure Prediction

**Algorithm:** Random Forest Classifier

The supervised learning model predicts the possibility of machine failure using machine characteristics and sensor readings.

Inputs:
- Machine Type
- Air Temperature (K)
- Process Temperature (K)
- Rotational Speed (RPM)
- Torque (Nm)
- Tool Wear (minutes)

Output:
- Failure probability
- Failure risk level

### Level 2: Anomaly Detection

**Algorithm:** Local Outlier Factor (LOF)

The anomaly detection model identifies unusual machine operating patterns by comparing sensor readings with learned normal operating patterns.

Output:
- Anomaly score
- Anomaly status

### Combined Machine Assessment

The system combines the results from both models to provide an overall machine condition assessment.

Possible results include:
- No Strong Warning
- Needs Inspection
- High Concern

*Note: An anomaly indicates an unusual sensor pattern; it does not guarantee that a machine will fail. The project uses the AI4I 2020 predictive maintenance dataset.*

## Project Architecture

```text
                 React Frontend
                  (Port 5173)
                       |
                       v
                Node.js Backend
                  (Port 5000)
                       |
              +--------+--------+
              |                 |
              v                 v
        PostgreSQL         Flask ML Service
          Database           (Port 8000)
                                  |
                                  v
                          Machine Learning
                           Random Forest
                                +
                               LOF
```

## Project Folder Structure

```text
MachineGuard-AI/
│
├── backend/
│   ├── src/
│   │   ├── config/
│   │   ├── controllers/
│   │   ├── routes/
│   │   └── server.js
│   ├── package.json
│   └── package-lock.json
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── App.jsx
│   │   └── App.css
│   └── package.json
│
├── ml/
│   ├── combined_prediction.py
│   ├── train.py
│   ├── prepare_data.py
│   └── experiments/
│
├── ml_service/
│   └── app.py
│
├── models/
│   ├── machine_failure_model.pkl
│   └── lof_balanced_fresh_holdout.pkl
│
├── data/
│   ├── raw/
│   └── processed/
│
├── notebooks/
├── outputs/
├── requirements.txt
└── README.md
```

## Installation and Setup

### Prerequisites

Install the following software:

- Node.js and npm
- Python 3
- PostgreSQL
- pgAdmin 4
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/MachineGuard-AI.git
cd MachineGuard-AI
```

### 2. Configure Python Environment

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

Install Python dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure PostgreSQL

1. Open PostgreSQL using pgAdmin 4.
2. Create a database for MachineGuard AI.
3. Configure the database connection in the backend environment file.
4. Ensure the required project tables are created.

Create `backend/.env`:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=your_database_name
DB_USER=your_postgres_username
DB_PASSWORD=your_postgres_password
PORT=5000
```

Replace the example values with your local PostgreSQL configuration.

**Important:** Never upload your actual `.env` file or database credentials to GitHub.

### 4. Start the Backend

Open a terminal:

```bash
cd backend
npm install
npm run dev
```

Backend runs at:

`http://localhost:5000`

Health check:

`http://localhost:5000/api/health`

Database check:

`http://localhost:5000/api/db-test`

### 5. Start the Machine Learning Service

Open another terminal in the project root and activate the Python environment.

Run:

```bash
python ml_service/app.py
```

ML service runs at:

`http://localhost:8000`

Health check:

`http://localhost:8000/health`

### 6. Start the Frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at:

`http://localhost:5173`

Open the frontend URL in your browser to use MachineGuard AI.

## API Endpoints

### Backend APIs

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Backend health check |
| GET | `/api/db-test` | Database connection test |
| GET | `/api/machines` | Retrieve machines |
| POST | `/api/machines` | Register a machine |
| GET | `/api/sensors/:machineId` | Retrieve sensor readings |
| POST | `/api/sensors/:machineId` | Save sensor readings |
| POST | `/api/predictions` | Generate a prediction |
| GET | `/api/predictions/history` | Retrieve prediction history |

### Machine Learning APIs

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | ML service health check |
| POST | `/predict` | Generate ML prediction |

## Model Evaluation

The project evaluates its models using classification and anomaly detection metrics.

**Random Forest:**
- Accuracy: 97.5%
- Precision: 60.98%
- Recall: 73.53%
- F1-score: 66.67%
- PR-AUC: 0.7490

**Local Outlier Factor:**
- Precision: 52.56%
- Recall: 66.47%
- F1-score: 58.70%
- Test False Positive Rate: 7.03%

These metrics are based on the project's evaluation experiments and should not be interpreted as guaranteed real-world industrial performance.

## Future Enhancements

- Real-time sensor integration.
- Automated maintenance alerts.
- Machine-wise performance analytics.
- Improved model evaluation using real industrial sensor data.
- Cloud deployment and remote monitoring.

## Author

**Abhishek Prashant Konge**

B.E. Artificial Intelligence and Data Science

MachineGuard AI – Predictive Maintenance Project
