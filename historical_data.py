
import requests
import pandas as pd
import os
from datetime import date, timedelta


def collect_historical_weather(city):
    geo_url = "https://geocoding-api.open-meteo.com/v1/search"

    geo_response = requests.get(
        geo_url,
        params={"name": city, "count": 1, "language": "en"},
        timeout=20
    )
    geo_response.raise_for_status()

    locations = geo_response.json().get("results", [])

    if not locations:
        raise ValueError("City not found.")

    location = locations[0]

    latitude = location["latitude"]
    longitude = location["longitude"]
    city_name = location["name"]

    end_date = date.today() - timedelta(days=5)
    start_date = end_date - timedelta(days=59)

    url = "https://archive-api.open-meteo.com/v1/archive"

    response = requests.get(
        url,
        params={
            "latitude": latitude,
            "longitude": longitude,
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "hourly": (
                "temperature_2m,relative_humidity_2m,"
                "surface_pressure,wind_speed_10m,cloud_cover"
            ),
            "timezone": "auto"
        },
        timeout=60
    )
    response.raise_for_status()

    data = response.json()["hourly"]

    df = pd.DataFrame({
        "timestamp": data["time"],
        "temperature": data["temperature_2m"],
        "humidity": data["relative_humidity_2m"],
        "pressure": data["surface_pressure"],
        "wind_speed": data["wind_speed_10m"],
        "cloudiness": data["cloud_cover"]
    })

    df["timestamp"] = pd.to_datetime(df["timestamp"])

    daily = df.groupby(
        df["timestamp"].dt.date
    ).agg({
        "temperature": "mean",
        "humidity": "mean",
        "pressure": "mean",
        "wind_speed": "mean",
        "cloudiness": "mean"
    }).reset_index()

    daily["city"] = city_name
    daily["feels_like"] = daily["temperature"]
    daily["condition"] = "Historical"

    daily = daily[[
        "timestamp",
        "city",
        "temperature",
        "feels_like",
        "humidity",
        "pressure",
        "wind_speed",
        "cloudiness",
        "condition"
    ]]

    os.makedirs("data", exist_ok=True)

    file_path = "data/historical_weather.csv"

    if os.path.exists(file_path):
        existing = pd.read_csv(file_path)

        existing = existing[
            existing["city"].str.lower() != city_name.lower()
        ]

        daily["timestamp"] = daily["timestamp"].astype(str)

        combined = pd.concat(
            [existing, daily],
            ignore_index=True
        )
    else:
        combined = daily

    combined.to_csv(file_path, index=False)

    print("Historical data imported successfully!")
    print("City:", city_name)
    print("Records:", len(daily))

    return city_name


if __name__ == "__main__":
    city = input("Enter city: ")
    collect_historical_weather(city)
