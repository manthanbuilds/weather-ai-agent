
from langchain_core.tools import tool
from tools.weather import get_weather, get_forecast


@tool
def get_weather_tool(city: str) -> dict:
    """
    Get current weather information for a city.

    Args:
        city: Name of the city.

    Returns:
        Weather information including temperature,
        humidity and weather description.
    """

    weather_data = get_weather(city)

    return weather_data


@tool
def get_forecast_tool(city: str, days: int = 1) -> dict:
    """
    Get weather forecast information for a city.

    Args:
        city: Name of the city.
        days: Number of forecast days (1 to 5).

    Returns:
        Forecast information including temperature,
        humidity, weather description and rain probability.
    """

    forecast_data = get_forecast(city, days)

    return forecast_data
