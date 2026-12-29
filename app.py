
import os
import requests
import streamlit as st
import pandas as pd
import plotly.express as px
from dotenv import load_dotenv

from data_collector import collect_weather
from historical_data import collect_historical_weather
from database import initialize_database, get_history
from forecast import get_forecast
from weather_alerts import generate_alerts
from time_series import forecast_temperature
from ml_models import train_models
from anomaly_detector import detect_anomalies

load_dotenv()
API_KEY = os.getenv("OPENWEATHER_API_KEY")

st.set_page_config(
    page_title="Weather Intelligence System",
    page_icon="🌦️",
    layout="wide"
)

initialize_database()

st.title("🌦️ Weather Intelligence & Forecast Analytics")
st.caption("Real-Time Monitoring | Machine Learning | Historical Analytics")

city = st.sidebar.text_input("Enter Any City", "Bangalore").strip()

if not city:
    st.warning("Enter a city name.")
    st.stop()

st.sidebar.write("Selected City:", city)


# LIVE WEATHER COLLECTION

st.sidebar.subheader("Live Weather")

if st.sidebar.button("Collect Latest Weather"):
    try:
        result = collect_weather(city)

        st.session_state.live_weather_city = result["city"]
        st.session_state.live_weather_query = city
        st.session_state.live_weather_message = (
            f"Weather collected successfully for {result['city']}!"
        )
        st.session_state.live_weather_error = None

    except Exception as e:
        st.session_state.live_weather_error = str(e)
        st.session_state.live_weather_message = None

if st.session_state.get("live_weather_query") == city:
    if st.session_state.get("live_weather_message"):
        st.success(st.session_state.live_weather_message)

if st.session_state.get("live_weather_error"):
    st.error("Live weather error: " + st.session_state.live_weather_error)


# DISPLAY LIVE WEATHER

st.divider()
st.subheader(f"🌍 Current Weather — {city}")

history_city = city

if st.session_state.get("live_weather_query") == city:
    history_city = st.session_state.get("live_weather_city", city)

try:
    history = get_history(history_city)

    if history.empty:
        history = get_history(city)

    if not history.empty:
        history["timestamp"] = pd.to_datetime(
            history["timestamp"], errors="coerce"
        )

        history = history.dropna(subset=["timestamp"])
        history = history.sort_values("timestamp")

        latest = history.iloc[-1]

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Temperature", f"{latest['temperature']:.1f} °C")
        c2.metric("Feels Like", f"{latest['feels_like']:.1f} °C")
        c3.metric("Humidity", f"{latest['humidity']:.0f}%")
        c4.metric("Pressure", f"{latest['pressure']:.0f} hPa")

        st.write(f"**Condition:** {latest['condition']}")
        st.write(f"**Wind Speed:** {latest['wind_speed']} m/s")

        st.subheader("🚨 Weather Alerts")

        alerts = generate_alerts(
            latest["temperature"],
            latest["humidity"],
            latest["wind_speed"],
            latest["condition"]
        )

        for alert in alerts:
            st.warning(alert)

        st.subheader("📈 Live Weather History")

        st.caption(
            f"Showing {len(history)} collected readings. "
            "Collect weather multiple times to build a trend."
        )

        fig = px.line(
            history,
            x="timestamp",
            y="temperature",
            title="Temperature History",
            markers=True
        )

        fig.update_traces(
            line=dict(width=3),
            marker=dict(size=9)
        )

        fig.update_layout(
            xaxis_title="Collection Time",
            yaxis_title="Temperature (°C)",
            hovermode="x unified"
        )

        st.plotly_chart(fig, use_container_width=True)

        col1, col2 = st.columns(2)

        with col1:
            fig = px.line(
                history,
                x="timestamp",
                y="humidity",
                title="Humidity Trend",
                markers=True
            )
            fig.update_traces(
                line=dict(width=3),
                marker=dict(size=8)
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            fig = px.line(
                history,
                x="timestamp",
                y="pressure",
                title="Pressure Trend",
                markers=True
            )
            fig.update_traces(
                line=dict(width=3),
                marker=dict(size=8)
            )
            st.plotly_chart(fig, use_container_width=True)

        st.subheader("Weather Database")
        st.dataframe(history, use_container_width=True)

    else:
        st.info(
            "No live weather readings collected yet. "
            "Use Collect Latest Weather in the sidebar."
        )

except Exception as e:
    st.error(f"Could not load live weather: {e}")


# AIR QUALITY

def load_air_quality(city_name):
    if not API_KEY:
        raise ValueError("OpenWeatherMap API key not found in .env.")

    geo_url = "https://geocoding-api.open-meteo.com/v1/search"

    geo_response = requests.get(
        geo_url,
        params={
            "name": city_name,
            "count": 1,
            "language": "en"
        },
        timeout=20
    )

    geo_response.raise_for_status()

    locations = geo_response.json().get("results", [])

    if not locations:
        raise ValueError("City not found by location service.")

    location = locations[0]

    air_url = "https://api.openweathermap.org/data/2.5/air_pollution"

    response = requests.get(
        air_url,
        params={
            "lat": location["latitude"],
            "lon": location["longitude"],
            "appid": API_KEY
        },
        timeout=20
    )

    response.raise_for_status()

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


# FORECAST AND AIR QUALITY

st.divider()
st.subheader("🌤️ Forecast & Air Quality")

if st.button("Load Forecast and Air Quality"):
    try:
        st.session_state.forecast_data = get_forecast(city)
        st.session_state.forecast_city = city
        st.session_state.forecast_error = None
    except Exception as e:
        st.session_state.forecast_error = str(e)
        st.session_state.forecast_city = None

    try:
        st.session_state.air_data = load_air_quality(city)
        st.session_state.air_city = city
        st.session_state.air_error = None
    except Exception as e:
        st.session_state.air_error = str(e)
        st.session_state.air_city = None

if st.session_state.get("forecast_city") == city:
    forecast_df = st.session_state.forecast_data

    st.subheader("5-Day Forecast")
    st.dataframe(forecast_df, use_container_width=True)

    fig = px.line(
        forecast_df,
        x="date",
        y="temperature",
        title="Forecast Temperature",
        markers=True
    )
    st.plotly_chart(fig, use_container_width=True)

if st.session_state.get("forecast_error"):
    st.error("Forecast error: " + st.session_state.forecast_error)

if st.session_state.get("air_city") == city:
    air = st.session_state.air_data

    st.subheader("Air Quality Index")

    a, b, c, d = st.columns(4)

    a.metric("AQI", air["AQI"])
    b.metric("Air Quality", air["Air Quality"])
    c.metric("PM2.5", air["PM2.5"])
    d.metric("PM10", air["PM10"])

    st.caption(f"Carbon Monoxide: {air['CO']} µg/m³")

if st.session_state.get("air_error"):
    st.error("Air quality error: " + st.session_state["air_error"])


# HISTORICAL DATA COLLECTION

st.divider()
st.subheader("📚 Historical Weather Data")

if st.button("Load Historical Data for Selected City"):
    try:
        with st.spinner("Downloading historical weather data..."):
            canonical_city = collect_historical_weather(city)

        st.session_state.historical_city = canonical_city
        st.session_state.historical_query = city

        st.success(f"Historical data loaded for {canonical_city}!")

    except Exception as e:
        st.error(f"Historical data error: {e}")


# HISTORICAL ANALYTICS

historical_file = "data/historical_weather.csv"

if os.path.exists(historical_file):

    historical_df = pd.read_csv(historical_file)

    available_cities = historical_df["city"].dropna().unique().tolist()

    matching_city = next(
        (name for name in available_cities if name.lower() == city.lower()),
        None
    )

    if matching_city is None:
        if st.session_state.get("historical_query", "").lower() == city.lower():
            matching_city = st.session_state.get("historical_city")

    if matching_city:

        city_df = historical_df[
            historical_df["city"].str.lower() == matching_city.lower()
        ].copy()

        st.success(
            f"Historical data available for {matching_city}: "
            f"{len(city_df)} daily records."
        )

        # ARIMA

        st.divider()
        st.subheader("📊 ARIMA Time-Series Forecasting")

        if st.button("Generate ARIMA Forecast"):
            try:
                with st.spinner("Generating ARIMA forecast..."):
                    result = forecast_temperature(matching_city)

                if result is not None:
                    st.session_state.arima_result = result
                    st.session_state.arima_city = matching_city
                else:
                    st.warning("At least 20 historical readings are required.")

            except Exception as e:
                st.error(f"ARIMA error: {e}")

        if st.session_state.get("arima_city") == matching_city:
            result = st.session_state.arima_result

            st.dataframe(result, use_container_width=True)

            fig = px.line(
                result,
                x="Forecast Step",
                y="Predicted Temperature",
                title="ARIMA Temperature Forecast",
                markers=True
            )
            st.plotly_chart(fig, use_container_width=True)

        # MACHINE LEARNING

        st.divider()
        st.subheader("🤖 Machine Learning")

        if st.button("Train XGBoost and LightGBM"):
            try:
                with st.spinner("Training machine learning models..."):
                    results = train_models(matching_city)

                if results is not None:
                    st.session_state.ml_results = results
                    st.session_state.ml_city = matching_city
                else:
                    st.warning("At least 30 historical records are required.")

            except Exception as e:
                st.error(f"Machine learning error: {e}")

        if st.session_state.get("ml_city") == matching_city:
            results = st.session_state.ml_results

            st.dataframe(results, use_container_width=True)

            fig = px.bar(
                results,
                x="Model",
                y=["MAE", "RMSE"],
                barmode="group",
                title="Machine Learning Model Comparison"
            )
            st.plotly_chart(fig, use_container_width=True)

        # ANOMALY DETECTION

        st.divider()
        st.subheader("🚨 Weather Anomaly Detection")

        if st.button("Run Anomaly Detection"):
            try:
                with st.spinner("Detecting unusual weather readings..."):
                    anomalies = detect_anomalies(matching_city)

                if anomalies is not None:
                    st.session_state.anomaly_results = anomalies
                    st.session_state.anomaly_city = matching_city

            except Exception as e:
                st.error(f"Anomaly detection error: {e}")

        if st.session_state.get("anomaly_city") == matching_city:
            anomalies = st.session_state.anomaly_results
            unusual = anomalies[anomalies["anomaly"] == True]

            st.metric("Unusual Weather Readings", len(unusual))

            st.dataframe(
                unusual,
                use_container_width=True
            )

            if not unusual.empty:
                fig = px.scatter(
                    anomalies,
                    x="timestamp",
                    y="temperature",
                    color="anomaly",
                    title="Weather Anomaly Detection",
                    hover_data=[
                        "humidity",
                        "pressure",
                        "wind_speed",
                        "anomaly_score"
                    ]
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No unusual readings detected.")

    else:
        st.info(
            "Click 'Load Historical Data for Selected City' "
            "to enable the analytics."
        )

else:
    st.info("Load historical weather data to begin analytics.")


st.divider()

st.caption(
    "Weather Intelligence System | Python | XGBoost | LightGBM | "
    "Statsmodels | NumPy | Pandas | SQLite | Streamlit | Plotly"
)
