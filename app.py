
from flask import Flask, render_template, jsonify, send_file, request
from prediction_model import predict_voltage, check_range
from arduino_reader import convert_soil_moisture
from ai_model import get_recommendations
from analytics import analyze_environment
from simulation import simulation
from pathlib import Path
from datetime import datetime
from threading import Lock
import pandas as pd
import os
import csv
import hmac
import math
import time

app = Flask(__name__)

app.register_blueprint(simulation)

API_KEY = os.environ.get("PMFC_API_KEY", "")

DATA_FOLDER = Path(__file__).resolve().parent / "data"
DATA_FOLDER.mkdir(exist_ok=True)

DATASET = DATA_FOLDER / "environment_dataset.csv"
LIVE_CSV = DATA_FOLDER / "live_predictions.csv"

df = pd.read_csv(DATASET)

lock = Lock()
history = []
last_received = 0

latest_data = {
    "connected": False,
    "status": "Waiting for Arduino connection",
    "temperature": None,
    "humidity": None,
    "soil_moisture": None,
    "predicted_voltage": None
}


def save_readings(data):

    exists = LIVE_CSV.exists() and LIVE_CSV.stat().st_size > 0

    with open(LIVE_CSV, "a", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(data.keys())
        )

        if not exists:
            writer.writeheader()

        writer.writerow(data)


@app.route("/")
def home():

    return render_template("index.html")


@app.route("/api/upload", methods=["POST"])
def upload():

    global latest_data, last_received

    supplied_key = request.headers.get("X-API-Key", "")

    if not API_KEY or not hmac.compare_digest(supplied_key, API_KEY):
        return jsonify({"error": "Unauthorized"}), 401

    incoming = request.get_json(silent=True)

    if not isinstance(incoming, dict):
        return jsonify({"error": "Invalid data"}), 400

    try:

        temperature = float(incoming["temperature"])
        humidity = float(incoming["humidity"])
        soil_raw = int(incoming["soil_raw"])

        if not (
            math.isfinite(temperature)
            and math.isfinite(humidity)
            and 0 <= temperature <= 50
            and 0 <= humidity <= 100
            and 0 <= soil_raw <= 1023
        ):
            return jsonify({
                "error": "Invalid sensor range"
            }), 400

    except (KeyError, ValueError, TypeError, OverflowError):

        return jsonify({
            "error": "Invalid sensor readings"
        }), 400

    soil_moisture = convert_soil_moisture(soil_raw)

    voltage = predict_voltage(
        temperature,
        humidity,
        soil_moisture
    )

    now = datetime.now()

    data = {

        "temperature": temperature,
        "humidity": humidity,
        "soil_raw": soil_raw,
        "soil_moisture": soil_moisture,
        "predicted_voltage": voltage,

        "prediction_status": check_range(
            temperature,
            humidity,
            soil_moisture
        ),

        "date": now.strftime("%Y-%m-%d"),
        "timestamp": now.strftime("%H:%M:%S"),
        "connected": True,
        "status": "Arduino Connected",

        "recommendation": get_recommendations(
            voltage,
            temperature,
            humidity,
            soil_moisture
        ),

        "source": "Arduino",
        "model": "Random Forest Regression",
        "training_source": "Synthetic dataset"

    }

    with lock:

        latest_data = data.copy()
        last_received = time.monotonic()

        history.append(data.copy())

        if len(history) > 50:
            history.pop(0)

        try:
            save_readings(data)

        except OSError as error:
            print("CSV logging error:", error)

    return jsonify({
        "success": True,
        "predicted_voltage": voltage
    })


@app.route("/api/readings")
def readings():

    with lock:

        data = latest_data.copy()

        if last_received and time.monotonic() - last_received > 30:

            data["connected"] = False
            data["status"] = "Arduino Offline - Last Known Readings"

        return jsonify(data)


@app.route("/api/history")
def reading_history():

    with lock:
        return jsonify(list(history))


@app.route("/api/dataset")
def dataset():

    return jsonify(df.to_dict(orient="records"))


@app.route("/api/analytics")
def analytics():

    return jsonify(analyze_environment())


@app.route("/download")
def download():

    return send_file(DATASET, as_attachment=True)


@app.route("/download/history")
def download_history():

    if LIVE_CSV.exists():

        return send_file(
            LIVE_CSV,
            as_attachment=True
        )

    return "No Arduino readings collected yet.", 404


if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False,
        use_reloader=False
    )
