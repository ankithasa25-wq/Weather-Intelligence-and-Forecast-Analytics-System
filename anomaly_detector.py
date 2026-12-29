
import pandas as pd
import numpy as np


def detect_anomalies(city):
    df = pd.read_csv("data/historical_weather.csv")

    df = df[
        df["city"].str.lower() == city.lower()
    ].copy()

    df = df.sort_values("timestamp").reset_index(drop=True)

    if len(df) < 10:
        print("At least 10 historical readings required.")
        return None

    features = [
        "temperature",
        "humidity",
        "pressure",
        "wind_speed"
    ]

    scores = []

    for feature in features:
        values = pd.to_numeric(df[feature], errors="coerce")

        median = values.median()
        mad = np.median(np.abs(values - median))

        if mad > 0:
            feature_score = (
                0.6745 * np.abs(values - median) / mad
            )
        else:
            std = values.std()

            if std > 0:
                feature_score = np.abs(values - median) / std
            else:
                feature_score = pd.Series(0.0, index=df.index)

        scores.append(feature_score.fillna(0))

    df["anomaly_score"] = pd.concat(
        scores,
        axis=1
    ).max(axis=1)

    threshold = df["anomaly_score"].quantile(0.95)

    df["anomaly"] = df["anomaly_score"] > threshold

    # Handle tied scores so unusual readings are not always zero.
    if df["anomaly"].sum() == 0:
        number_to_flag = max(1, int(np.ceil(len(df) * 0.05)))

        highest_scores = df["anomaly_score"].nlargest(
            number_to_flag
        ).index

        df.loc[highest_scores, "anomaly"] = True

    filename = f"anomaly_results_{city.replace(' ', '_')}.csv"

    df.to_csv(filename, index=False)

    unusual = df[df["anomaly"]]

    print("\nWEATHER ANOMALY ANALYSIS")
    print("City:", city)
    print("Total readings:", len(df))
    print("Unusual readings:", len(unusual))

    print("\nDetected unusual readings:")

    print(
        unusual[[
            "city",
            "timestamp",
            "temperature",
            "humidity",
            "pressure",
            "wind_speed",
            "anomaly_score"
        ]].to_string(index=False)
    )

    return df


if __name__ == "__main__":
    city = input("Enter city: ")
    detect_anomalies(city)
