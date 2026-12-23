
from flask import Blueprint, request, jsonify
from prediction_model import predict_voltage, check_range
import math

simulation = Blueprint("simulation", __name__)


@simulation.route("/api/simulate", methods=["POST"])
def simulate():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid input"}), 400

    try:

        temperature = float(data["temperature"])
        humidity = float(data["humidity"])
        soil_moisture = float(data["soil_moisture"])

    except (KeyError, TypeError, ValueError, OverflowError):

        return jsonify({
            "error": "Please enter valid numerical values"
        }), 400

    if not (
        math.isfinite(temperature)
        and math.isfinite(humidity)
        and math.isfinite(soil_moisture)
        and 0 <= temperature <= 50
        and 0 <= humidity <= 100
        and 0 <= soil_moisture <= 100
    ):

        return jsonify({
            "error": "Input values are outside valid limits"
        }), 400

    voltage = predict_voltage(
        temperature,
        humidity,
        soil_moisture
    )

    status = check_range(
        temperature,
        humidity,
        soil_moisture
    )

    return jsonify({

        "temperature": temperature,
        "humidity": humidity,
        "soil_moisture": soil_moisture,
        "predicted_voltage": voltage,
        "prediction_status": status,
        "model": "Random Forest Regression",
        "source": "Simulation",
        "training_source": "Synthetic dataset"

    })
