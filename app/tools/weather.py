
import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("WEATHER_API_KEY")


# CURRENT WEATHER
def get_weather(city):

    if not API_KEY:
        raise ValueError("API key is missing")

    url = "https://api.openweathermap.org/data/2.5/weather"

    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric"
    }

    response = requests.get(
        url,
        params=params,
        timeout=15
    )

    response.raise_for_status()

    data = response.json()

    return {
    "city": data["name"],
    "temperature": data["main"]["temp"],
    "humidity": data["main"]["humidity"],
    "description": data["weather"][0]["description"],
    "wind_speed": round(data["wind"]["speed"] * 3.6, 1)
}

# WEATHER FORECAST
def get_forecast(city, days=1):

    if not API_KEY:
        raise ValueError("API key is missing")

    if not isinstance(days, int) or not 1 <= days <= 5:
        raise ValueError("Days must be between 1 and 5")

    url = "https://api.openweathermap.org/data/2.5/forecast"

    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric"
    }

    response = requests.get(
        url,
        params=params,
        timeout=15
    )

    response.raise_for_status()

    data = response.json()

    forecast_entries = data["list"][:days * 8]

    forecasts = []

    for item in forecast_entries:

        forecasts.append({
            "datetime": item["dt_txt"],
            "temperature": item["main"]["temp"],
            "humidity": item["main"]["humidity"],
            "description": item["weather"][0]["description"],
            "rain_probability": round(
                item.get("pop", 0) * 100
            )
        })

    return {
        "city": data["city"]["name"],
        "forecast": forecasts
    }
