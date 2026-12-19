
from flask import Flask, render_template, jsonify, send_file
from arduino_reader import read_sensor_data, PORT, BAUD_RATE
from ai_model import get_recommendations
from analytics import analyze_environment
from pathlib import Path
from datetime import datetime
from threading import Thread, Lock
import pandas as pd
import serial
import time
import csv

app = Flask(__name__)

DATA_FOLDER = Path(__file__).resolve().parent / "data"
DATA_FOLDER.mkdir(exist_ok=True)

DATASET = DATA_FOLDER / "environment_dataset.csv"
LIVE_CSV = DATA_FOLDER / "live_predictions.csv"

df = pd.read_csv(DATASET)

lock = Lock()

latest_data = {
    "connected": False,
    "status": "Waiting for Arduino connection",
    "temperature": None,
    "humidity": None,
    "soil_moisture": None,
    "predicted_voltage": None
}

history = []


# Save actual sensor readings and predicted voltage

def save_readings(data):

    exists = (
        LIVE_CSV.exists()
        and LIVE_CSV.stat().st_size > 0
    )

    with open(
        LIVE_CSV,
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(data.keys())
        )

        if not exists:
            writer.writeheader()

        writer.writerow(data)


# Update connection status

def set_disconnected(message):

    global latest_data

    with lock:

        latest_data = {
            "connected": False,
            "status": message,
            "temperature": None,
            "humidity": None,
            "soil_moisture": None,
            "predicted_voltage": None
        }


# Continuously collect Arduino readings

def monitor_arduino():

    global latest_data

    while True:

        try:

            set_disconnected("Connecting to Arduino")

            with serial.Serial(
                PORT,
                BAUD_RATE,
                timeout=3
            ) as arduino:

                time.sleep(2)

                print("Arduino connected successfully")

                while True:

                    data = read_sensor_data(arduino)

                    if data is None:

                        set_disconnected(
                            "Waiting for valid sensor readings"
                        )

                        continue

                    now = datetime.now()

                    data["date"] = now.strftime("%Y-%m-%d")

                    data["timestamp"] = now.strftime("%H:%M:%S")

                    data["connected"] = True

                    data["status"] = "Arduino Connected"

                    data["recommendation"] = get_recommendations(
                        data["predicted_voltage"],
                        data["temperature"],
                        data["humidity"],
                        data["soil_moisture"]
                    )

                    data["source"] = "Arduino"

                    data["model"] = "Random Forest Regression"

                    data["training_source"] = "Synthetic dataset"

                    with lock:

                        latest_data = data.copy()

                        history.append(data.copy())

                        if len(history) > 50:
                            history.pop(0)

                    try:

                        save_readings(data)

                    except OSError as error:

                        print("CSV logging error:", error)

                    print(
                        "Predicted Voltage:",
                        data["predicted_voltage"],
                        "V"
                    )

        except (serial.SerialException, OSError):

            set_disconnected(
                "Waiting for Arduino connection"
            )

            time.sleep(3)


# Homepage

@app.route("/")
def home():

    return render_template("index.html")


# Latest sensor readings

@app.route("/api/readings")
def readings():

    with lock:

        return jsonify(latest_data.copy())


# Predicted voltage history

@app.route("/api/history")
def reading_history():

    with lock:

        return jsonify(list(history))


# Reference training dataset

@app.route("/api/dataset")
def dataset():

    return jsonify(
        df.to_dict(orient="records")
    )


# Environmental correlation analysis

@app.route("/api/analytics")
def analytics():

    return jsonify(
        analyze_environment()
    )


# Download training dataset

@app.route("/download")
def download():

    return send_file(
        DATASET,
        as_attachment=True
    )


# Download live sensor readings and predictions

@app.route("/download/history")
def download_history():

    if LIVE_CSV.exists():

        return send_file(
            LIVE_CSV,
            as_attachment=True
        )

    return "No Arduino readings collected yet.", 404


# Start application

if __name__ == "__main__":

    monitoring_thread = Thread(
        target=monitor_arduino,
        daemon=True
    )

    monitoring_thread.start()

    app.run(
        debug=False,
        use_reloader=False
    )
