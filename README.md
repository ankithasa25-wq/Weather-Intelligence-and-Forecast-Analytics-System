
# Weather Intelligence & Forecast Analytics System

An interactive weather analytics application that combines real-time weather monitoring, historical data analysis, machine learning, time-series forecasting, and anomaly detection.

## Features

- **Real-Time Weather Monitoring:** Collects live weather information for different cities using the OpenWeatherMap API.
- **Historical Weather Analysis:** Downloads historical weather data using the Open-Meteo API.
- **ARIMA Forecasting:** Predicts future temperature trends using time-series analysis.
- **Machine Learning:** Uses XGBoost and LightGBM to predict next-day temperature.
- **Anomaly Detection:** Identifies unusual weather readings using statistical anomaly scoring.
- **5-Day Weather Forecast:** Displays upcoming weather conditions.
- **Air Quality Monitoring:** Tracks AQI, PM2.5, PM10, and CO levels.
- **Weather Alerts:** Generates alerts based on temperature, humidity, wind speed, and weather conditions.
- **Interactive Dashboard:** Visualizes weather trends and model results using Streamlit and Plotly.

## Technologies Used

- Python
- Pandas
- NumPy
- XGBoost
- LightGBM
- Statsmodels
- Streamlit
- Plotly
- SQLite
- Requests
- OpenWeatherMap API
- Open-Meteo API

## Project Structure

```text
Weather_App/
│
├── app.py
├── main.py
├── data_collector.py
├── historical_data.py
├── database.py
├── forecast.py
├── time_series.py
├── ml_models.py
├── anomaly_detector.py
├── weather_alerts.py
├── requirements.txt
├── README.md
├── .env
│
├── data/
│   ├── weather_history.csv
│   └── historical_weather.csv
│
└── weather_intelligence.db
```

## Installation

1. Clone the repository.

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

2. Navigate to the project folder.

```bash
cd Weather_App
```

3. Install dependencies.

```bash
pip install -r requirements.txt
```

4. Create a `.env` file and add your OpenWeatherMap API key.

```text
OPENWEATHER_API_KEY=your_api_key
```

5. Start the dashboard.

```bash
python -m streamlit run app.py
```

## How It Works

1. Enter a city in the dashboard.
2. Collect real-time weather readings.
3. Download historical weather data.
4. Generate ARIMA temperature forecasts.
5. Train XGBoost and LightGBM models.
6. Run anomaly detection on historical readings.
7. Explore weather forecasts, air quality, alerts, and interactive visualizations.

## Machine Learning

The system uses:

- **XGBoost:** Predicts the next day's temperature using historical weather features.
- **LightGBM:** Provides an additional machine learning prediction model.
- **ARIMA:** Performs time-series temperature forecasting.
- **Statistical Anomaly Detection:** Identifies unusual weather observations.

## Future Improvements

- Real-time weather anomaly alerts.
- ESP32-based environmental sensor integration.
- IoT-based weather monitoring.
- Automated model retraining.
- Extended historical datasets and improved forecasting.

## Author

Developed as a Python-based weather intelligence and machine learning project.
