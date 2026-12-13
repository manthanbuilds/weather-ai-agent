import requests


def get_user_location():

    url = "https://ipapi.co/json/"

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        data = response.json()

        city = data.get("city")

        if not city:
            raise ValueError("City could not be detected")

        return {
            "city": city,
            "region": data.get("region"),
            "country": data.get("country_name")
        }

    except requests.RequestException as error:
        raise RuntimeError(f"IP location detection failed: {error}")


def get_city_from_coordinates(latitude, longitude):

    url = "https://nominatim.openstreetmap.org/reverse"

    headers = {
        "User-Agent": "WeatherAIAgent/1.0"
    }

    params = {
        "lat": latitude,
        "lon": longitude,
        "format": "jsonv2"
    }

    try:
        response = requests.get(
            url,
            params=params,
            headers=headers,
            timeout=10
        )

        response.raise_for_status()

        data = response.json()
        address = data.get("address", {})

        city = (
            address.get("city")
            or address.get("town")
            or address.get("village")
            or address.get("municipality")
        )

        if not city:
            raise ValueError("City could not be resolved")

        return {
            "city": city,
            "region": address.get("state"),
            "country": address.get("country")
        }

    except requests.RequestException as error:
        raise RuntimeError(f"GPS reverse geocoding failed: {error}")