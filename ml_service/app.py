
import os
import sys

# Add project root to Python import path
PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from flask import Flask, request, jsonify
from ml.combined_prediction import predict_machine

app = Flask(__name__)


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "success": True,
        "message": "MachineGuard AI ML Service is running!"
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "success": True,
        "status": "Healthy",
        "service": "MachineGuard AI ML Service"
    })


# Real ML Prediction API
@app.route("/predict", methods=["POST"])
def predict():

    try:
        data = request.get_json()

        if not data:
            return jsonify({
                "success": False,
                "message": "Request body is required."
            }), 400

        required_fields = [
            "machine_type",
            "air_temperature",
            "process_temperature",
            "rotational_speed",
            "torque",
            "tool_wear"
        ]

        missing_fields = [
            field for field in required_fields
            if field not in data
        ]

        if missing_fields:
            return jsonify({
                "success": False,
                "message": "Missing required fields.",
                "missing_fields": missing_fields
            }), 400

        machine_type = str(data["machine_type"]).upper()

        if machine_type not in ["L", "M", "H"]:
            return jsonify({
                "success": False,
                "message": "Machine type must be L, M, or H."
            }), 400

        numeric_fields = required_fields[1:]

        sensor_values = {}

        for field in numeric_fields:
            try:
                value = float(data[field])
            except (ValueError, TypeError):
                return jsonify({
                    "success": False,
                    "message": f"{field} must be a valid number."
                }), 400

            if not __import__("math").isfinite(value) or value < 0:
                return jsonify({
                    "success": False,
                    "message": f"{field} must be a finite, non-negative number."
                }), 400

            sensor_values[field] = value

        result = predict_machine(
            machine_type,
            sensor_values["air_temperature"],
            sensor_values["process_temperature"],
            sensor_values["rotational_speed"],
            sensor_values["torque"],
            sensor_values["tool_wear"]
        )

        return jsonify({
            "success": True,
            "message": "Machine prediction generated successfully.",
            "prediction": result
        }), 200

    except Exception as error:
        app.logger.exception("Prediction error")

        return jsonify({
            "success": False,
            "message": "Unable to generate machine prediction."
        }), 500


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=8000,
        debug=True
    )
