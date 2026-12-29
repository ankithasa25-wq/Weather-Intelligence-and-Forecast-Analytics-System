
import os
import requests
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv
from database import initialize_database, save_weather

load_dotenv()
API_KEY = os.getenv("OPENWEATHER_API_KEY")


def collect_weather(city):
    if not API_KEY:
        raise ValueError("API key not found in .env")

    url = "https://api.openweathermap.org/data/2.5/weather"

    response = requests.get(
        url,
        params={"q": city, "appid": API_KEY, "units": "metric"},
        timeout=15
    )
    response.raise_for_status()
    data = response.json()

    weather = {
        "timestamp": datetime.now().isoformat(),
        "city": data["name"],
        "temperature": data["main"]["temp"],
        "feels_like": data["main"]["feels_like"],
        "humidity": data["main"]["humidity"],
        "pressure": data["main"]["pressure"],
        "wind_speed": data["wind"]["speed"],
        "cloudiness": data["clouds"]["all"],
        "condition": data["weather"][0]["main"]
    }

    initialize_database()
    save_weather(weather)

    os.makedirs("data", exist_ok=True)
    pd.DataFrame([weather]).to_csv(
        "data/weather_history.csv",
        mode="a",
        header=not os.path.exists("data/weather_history.csv"),
        index=False
    )

    return weather


if __name__ == "__main__":
    city = input("Enter city: ")
    try:
        result = collect_weather(city)
        print("\nWEATHER DATA SAVED SUCCESSFULLY")
        for key, value in result.items():
            print(f"{key}: {value}")
    except Exception as error:
        print("Error:", error)
