
import serial
import time
from prediction_model import predict_voltage, check_range

PORT = "COM5"
BAUD_RATE = 9600

# Temporary calibration values
# Replace after actual sensor calibration

DRY_VALUE = 1023
WET_VALUE = 0


def convert_soil_moisture(raw):

    percentage = (
        (DRY_VALUE - raw)
        / (DRY_VALUE - WET_VALUE)
    ) * 100

    return round(max(0, min(100, percentage)), 2)


def read_sensor_data(arduino):

    line = arduino.readline().decode(
        "utf-8",
        errors="ignore"
    ).strip()

    values = line.split(",")

    if len(values) != 3:
        return None

    try:

        temperature = float(values[0])
        humidity = float(values[1])
        soil_raw = int(values[2])

        soil_moisture = convert_soil_moisture(soil_raw)

        voltage = predict_voltage(
            temperature,
            humidity,
            soil_moisture
        )

        return {
            "temperature": temperature,
            "humidity": humidity,
            "soil_raw": soil_raw,
            "soil_moisture": soil_moisture,
            "predicted_voltage": voltage,
            "prediction_status": check_range(
                temperature,
                humidity,
                soil_moisture
            )
        }

    except ValueError:

        return None


if __name__ == "__main__":

    try:

        with serial.Serial(
            PORT,
            BAUD_RATE,
            timeout=3
        ) as arduino:

            time.sleep(2)

            print("Arduino Connected Successfully")
            print("Random Forest Model Ready")

            while True:

                data = read_sensor_data(arduino)

                if data is None:
                    continue

                print("\nTemperature:", data["temperature"], "C")

                print("Humidity:", data["humidity"], "%")

                print("Soil Moisture:", data["soil_moisture"], "%")

                print("Predicted Voltage:", data["predicted_voltage"], "V")

                print(data["prediction_status"])

                print("-" * 45)

    except serial.SerialException:

        print("Waiting for Arduino connection.")

    except KeyboardInterrupt:

        print("Monitoring stopped.")
