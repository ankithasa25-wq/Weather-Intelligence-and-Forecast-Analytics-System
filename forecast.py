
import os
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("OPENWEATHER_API_KEY")


def get_forecast(city):
    if not API_KEY:
        raise ValueError("OpenWeatherMap API key not found.")

    url = "https://api.openweathermap.org/data/2.5/forecast"

    response = requests.get(
        url,
        params={
            "q": city,
            "appid": API_KEY,
            "units": "metric"
        },
        timeout=20
    )

    if response.status_code != 200:
        raise ValueError(
            f"Weather forecast API error {response.status_code}: "
            f"{response.text}"
        )

    data = response.json()

    records = []

    for item in data["list"]:
        records.append({
            "date": item["dt_txt"],
            "temperature": item["main"]["temp"],
            "humidity": item["main"]["humidity"],
            "condition": item["weather"][0]["main"],
            "wind_speed": item["wind"]["speed"]
        })

    return pd.DataFrame(records)


def get_air_quality(city):
    if not API_KEY:
        raise ValueError("OpenWeatherMap API key not found.")

    geo_url = "https://api.openweathermap.org/geo/1.0/direct"

    geo_response = requests.get(
        geo_url,
        params={
            "q": city,
            "limit": 1,
            "appid": API_KEY
        },
        timeout=20
    )

    if geo_response.status_code != 200:
        raise ValueError(
            f"Geocoding API error {geo_response.status_code}: "
            f"{geo_response.text}"
        )

    locations = geo_response.json()

    if not locations:
        raise ValueError("City not found.")

    lat = locations[0]["lat"]
    lon = locations[0]["lon"]

    url = "https://api.openweathermap.org/data/2.5/air_pollution"

    response = requests.get(
        url,
        params={
            "lat": lat,
            "lon": lon,
            "appid": API_KEY
        },
        timeout=20
    )

    if response.status_code != 200:
        raise ValueError(
            f"Air quality API error {response.status_code}: "
            f"{response.text}"
        )

    data = response.json()["list"][0]
    aqi = data["main"]["aqi"]

    labels = {
        1: "Good",
        2: "Fair",
        3: "Moderate",
        4: "Poor",
        5: "Very Poor"
    }

    return {
        "AQI": aqi,
        "Air Quality": labels.get(aqi, "Unknown"),
        "PM2.5": data["components"]["pm2_5"],
        "PM10": data["components"]["pm10"],
        "CO": data["components"]["co"]
    }
