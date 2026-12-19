
import pandas as pd
from pathlib import Path


# Dataset location

DATASET = (
    Path(__file__).resolve().parent
    / "data"
    / "environment_dataset.csv"
)


# Interpret correlation strength

def interpret_correlation(value):

    if pd.isna(value):
        return "Insufficient data"

    strength = abs(value)

    if strength >= 0.8:
        level = "Very strong"

    elif strength >= 0.6:
        level = "Strong"

    elif strength >= 0.4:
        level = "Moderate"

    elif strength >= 0.2:
        level = "Weak"

    else:
        return "Very weak correlation"

    direction = "positive" if value > 0 else "negative"

    return f"{level} {direction} correlation"


# Environmental correlation analysis

def analyze_environment():

    df = pd.read_csv(DATASET)

    humidity_corr = df["humidity"].corr(
        df["voltage"]
    )

    temperature_corr = df["temperature"].corr(
        df["voltage"]
    )

    soil_corr = df["soil_moisture"].corr(
        df["voltage"]
    )

    # Find highest recorded voltage

    best = df.loc[df["voltage"].idxmax()]

    # Find lowest recorded voltage

    worst = df.loc[df["voltage"].idxmin()]

    # Prepare analysis results

    results = {

        "total_observations": len(df),

        "average_voltage": round(
            float(df["voltage"].mean()), 3
        ),

        "maximum_voltage": float(
            df["voltage"].max()
        ),

        "minimum_voltage": float(
            df["voltage"].min()
        ),

        "humidity_correlation": round(
            float(humidity_corr), 3
        ),

        "temperature_correlation": round(
            float(temperature_corr), 3
        ),

        "soil_correlation": round(
            float(soil_corr), 3
        ),

        "humidity_analysis":
            interpret_correlation(humidity_corr),

        "temperature_analysis":
            interpret_correlation(temperature_corr),

        "soil_analysis":
            interpret_correlation(soil_corr),

        "best_conditions": {
            "humidity": float(best["humidity"]),
            "temperature": float(best["temperature"]),
            "soil_moisture": float(best["soil_moisture"]),
            "voltage": float(best["voltage"])
        },

        "worst_conditions": {
            "humidity": float(worst["humidity"]),
            "temperature": float(worst["temperature"]),
            "soil_moisture": float(worst["soil_moisture"]),
            "voltage": float(worst["voltage"])
        }
    }

    return results


# Test the analytics module

if __name__ == "__main__":

    results = analyze_environment()

    print("\nPOWER PLANT AI")
    print("ENVIRONMENTAL CORRELATION ANALYSIS")
    print("-" * 45)

    for key, value in results.items():

        print(f"{key}: {value}")
