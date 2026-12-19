import os
import serial
import requests
import time

PORT = "COM3"
BAUD_RATE = 9600

SERVER_URL = os.environ.get("SERVER_URL", "")
API_KEY = os.environ.get("PMFC_API_KEY", "")

if not SERVER_URL or not API_KEY:
    raise SystemExit("Configure SERVER_URL and PMFC_API_KEY first.")

while True:
    try:
        with serial.Serial(
            PORT, BAUD_RATE, timeout=3
        ) as arduino:

            time.sleep(2)
            print("Arduino Connected Successfully")

            while True:
                line = arduino.readline().decode(
                    "utf-8", errors="ignore"
                ).strip()

                values = line.split(",")

                if len(values) != 3:
                    continue

                try:
                    data = {
                        "temperature": float(values[0]),
                        "humidity": float(values[1]),
                        "soil_raw": int(values[2])
                    }

                    response = requests.post(
                        SERVER_URL.rstrip("/") + "/api/upload",
                        json=data,
                        headers={"X-API-Key": API_KEY},
                        timeout=30
                    )

                    if response.status_code == 200:
                        print("Data sent successfully:", data)
                    else:
                        print("Server error:", response.status_code)

                except ValueError:
                    continue

                except requests.RequestException as error:
                    print("Network error:", error)
                    time.sleep(5)

    except serial.SerialException:
        print("Waiting for Arduino connection...")
        time.sleep(5)