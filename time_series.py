
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA


def forecast_temperature(city, steps=5):
    df = pd.read_csv("data/historical_weather.csv")

    df = df[df["city"].str.lower() == city.lower()]

    if len(df) < 20:
        print("Collect at least 20 historical readings first.")
        return None

    df = df.sort_values("timestamp")

    temperatures = df["temperature"].astype(float)

    model = ARIMA(
        temperatures,
        order=(2, 1, 2)
    )

    fitted_model = model.fit()

    forecast = fitted_model.forecast(steps=steps)

    result = pd.DataFrame({
        "Forecast Step": range(1, steps + 1),
        "Predicted Temperature": forecast.values
    })

    result.to_csv("time_series_forecast.csv", index=False)

    return result


if __name__ == "__main__":
    city = input("Enter city: ")

    result = forecast_temperature(city)

    if result is not None:
        print("\nARIMA TEMPERATURE FORECAST")
        print(result)
