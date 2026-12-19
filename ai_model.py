
import pandas as pd
import random
from sklearn.ensemble import IsolationForest

# Generate simulated training data

rng = random.Random(42)

training_data = []

for i in range(1000):

    training_data.append({
        "voltage": rng.uniform(1.2, 1.6),
        "temperature": rng.uniform(25, 32),
        "humidity": rng.uniform(55, 80),
        "soil_moisture": rng.uniform(50, 85)
    })


# Convert training data into a DataFrame

df = pd.DataFrame(training_data)


# Create and train the AI model

model = IsolationForest(
    n_estimators=100,
    contamination=0.05,
    random_state=42
)

model.fit(df)


# Anomaly detection

def detect_anomaly(voltage, temperature,
                   humidity, soil_moisture):

    sample = pd.DataFrame([{
        "voltage": voltage,
        "temperature": temperature,
        "humidity": humidity,
        "soil_moisture": soil_moisture
    }])

    prediction = model.predict(sample)[0]

    if prediction == -1:
        return "Anomaly Detected"

    return "Normal"


# Smart recommendation system

def get_recommendations(voltage, temperature,
                        humidity, soil_moisture):

    recommendations = []

    if soil_moisture < 40:
        recommendations.append(
            "Low soil moisture. Check soil conditions and water if needed."
        )

    if temperature > 35:
        recommendations.append(
            "High temperature. Consider providing shade."
        )

    if humidity < 40:
        recommendations.append(
            "Low humidity. Monitor surrounding environmental conditions."
        )

    if voltage < 1.0:
        recommendations.append(
            "Low voltage. Inspect electrode connections and soil conditions."
        )

    if soil_moisture > 90:
        recommendations.append(
            "High soil moisture. Check for excessive watering."
        )

    if not recommendations:
        recommendations.append(
            "No threshold warnings. Continue regular monitoring."
        )

    return " | ".join(recommendations)


# Test the model

if __name__ == "__main__":

    print("AI Model Successfully Trained")

    print(detect_anomaly(1.4, 28, 65, 70))

    print(detect_anomaly(0.2, 45, 20, 10))
