
def generate_alerts(temperature, humidity, wind_speed, condition):
    alerts = []

    if temperature >= 40:
        alerts.append("Extreme heat alert: Stay hydrated and avoid direct sunlight.")
    elif temperature >= 35:
        alerts.append("High temperature: Avoid prolonged outdoor activity.")

    if humidity >= 80:
        alerts.append("High humidity: Expect uncomfortable and humid conditions.")

    if wind_speed >= 15:
        alerts.append("Strong wind alert: Be cautious outdoors.")

    if condition.lower() in ["thunderstorm", "rain", "drizzle"]:
        alerts.append("Rain alert: Carry an umbrella and travel carefully.")

    if not alerts:
        alerts.append("Weather conditions are currently within the selected alert thresholds.")

    return alerts
