
import pandas as pd
from pathlib import Path
from sklearn.ensemble import RandomForestRegressor


# Dataset location

DATASET = (
    Path(__file__).resolve().parent
    / "data"
    / "environment_dataset.csv"
)


# Load training dataset

df = pd.read_csv(DATASET)


# Input features

X = df[
    ["temperature", "humidity", "soil_moisture"]
]


# Target output

y = df["voltage"]


# Create Random Forest model

model = RandomForestRegressor(
    n_estimators=100,
    random_state=42
)


# Train the model

model.fit(X, y)


# Voltage prediction function

def predict_voltage(temperature, humidity, soil_moisture):

    sample = pd.DataFrame([{
        "temperature": temperature,
        "humidity": humidity,
        "soil_moisture": soil_moisture
    }])

    prediction = model.predict(sample)[0]

    return round(float(prediction), 3)


# Check whether readings are within training range

def check_range(temperature, humidity, soil_moisture):

    readings = {
        "temperature": temperature,
        "humidity": humidity,
        "soil_moisture": soil_moisture
    }

    warnings = []

    for feature, value in readings.items():

        if value < X[feature].min() or value > X[feature].max():

            warnings.append(feature)

    if warnings:

        return "Outside training range: " + ", ".join(warnings)

    return "Within individual training ranges"


# Test the prediction model

if __name__ == "__main__":

    print("=" * 45)
    print("POWER PLANT AI - VOLTAGE PREDICTION")
    print("=" * 45)

    print("Model: Random Forest Regression")
    print("Training observations:", len(df))
    print("Model trained successfully")

    while True:

        try:

            print("\nEnter environmental readings")

            temperature = float(
                input("Temperature (C): ")
            )

            humidity = float(
                input("Humidity (%): ")
            )

            soil = float(
                input("Soil Moisture (%): ")
            )

            voltage = predict_voltage(
                temperature,
                humidity,
                soil
            )

            print("-" * 45)

            print("Predicted Voltage:", voltage, "V")

            print(check_range(
                temperature,
                humidity,
                soil
            ))

            print("Prediction based on synthetic training data.")

        except ValueError:

            print("Please enter valid numerical readings.")

        except KeyboardInterrupt:

            print("\nPrediction stopped.")

            break
