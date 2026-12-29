
import sqlite3
import pandas as pd
import os

DB_PATH = "weather_intelligence.db"


def initialize_database():
    conn = sqlite3.connect(DB_PATH)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS weather (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            city TEXT,
            temperature REAL,
            feels_like REAL,
            humidity REAL,
            pressure REAL,
            wind_speed REAL,
            cloudiness REAL,
            condition TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_weather(data):
    conn = sqlite3.connect(DB_PATH)

    pd.DataFrame([data]).to_sql(
        "weather", conn, if_exists="append", index=False
    )

    conn.close()


def get_history(city=None):
    conn = sqlite3.connect(DB_PATH)

    if city:
        df = pd.read_sql_query(
            "SELECT * FROM weather WHERE city = ? ORDER BY timestamp",
            conn, params=(city,)
        )
    else:
        df = pd.read_sql_query(
            "SELECT * FROM weather ORDER BY timestamp", conn
        )

    conn.close()
    return df


if __name__ == "__main__":
    initialize_database()
    print("Weather database initialized successfully!")
