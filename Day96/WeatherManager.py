from datetime import date

import requests

from weather_code_data import UNKNOWN_WEATHER, WEATHER_CODES

GEOCODING_API_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_API_URL = "https://api.open-meteo.com/v1/forecast"
TIMEOUT_IN_SECONDS = 10
MAXIMUM_CITIES = 10
FORECAST_DAYS = 7
CURRENT_FIELDS = ("temperature_2m", "apparent_temperature", "relative_humidity_2m", "precipitation",
                  "wind_speed_10m", "weather_code")
DAILY_FIELDS = ("weather_code", "temperature_2m_max", "temperature_2m_min", "precipitation_probability_max")


class WeatherManager:
    """
    Fetches cities and their weather from Open-Meteo. A failed request raises a requests.RequestException.
    """

    @staticmethod
    def get_json(url, parameters):
        """
        Fetches JSON data from an API.

        Args:
            url (str): The URL of the API.
            parameters (dict): The query parameters to send.

        Returns:
            dict: The data returned by the API.
        """
        response = requests.get(url=url, params=parameters, timeout=TIMEOUT_IN_SECONDS)
        response.raise_for_status()
        return response.json()

    def find_cities(self, city_name):
        """
        Finds the cities that match a name.

        Args:
            city_name (str): The name to search for.

        Returns:
            list[dict]: The label, latitude and longitude of each city. It is empty if no city matches.
        """
        parameters = {"name": city_name, "count": MAXIMUM_CITIES, "language": "en", "format": "json"}
        # Open-Meteo leaves out "results" when there is no match.
        results = self.get_json(url=GEOCODING_API_URL, parameters=parameters).get("results", [])
        return [
            {
                "label": ", ".join(filter(None, (city["name"], city.get("admin1"), city.get("country")))),
                "latitude": city["latitude"],
                "longitude": city["longitude"],
            }
            for city in results
        ]

    def get_weather(self, latitude, longitude):
        """
        Fetches the current conditions and the daily forecast of a place.

        Args:
            latitude (float): The latitude of the place.
            longitude (float): The longitude of the place.

        Returns:
            tuple[dict, list[dict]]: The current conditions, and the forecast of each day.
        """
        weather_data = self.get_json(url=FORECAST_API_URL, parameters={
            "latitude": latitude,
            "longitude": longitude,
            "current": ",".join(CURRENT_FIELDS),
            "daily": ",".join(DAILY_FIELDS),
            "forecast_days": FORECAST_DAYS,
            "timezone": "auto",
        })

        current = weather_data["current"]
        current["weather"] = WEATHER_CODES.get(current["weather_code"], UNKNOWN_WEATHER)

        # The API returns one list per field, so regroup the values by day.
        daily = weather_data["daily"]
        forecast = []
        for index, day in enumerate(daily["time"]):
            daily_forecast = {field: daily[field][index] for field in DAILY_FIELDS}
            daily_forecast["date"] = date.fromisoformat(day)
            daily_forecast["weather"] = WEATHER_CODES.get(daily_forecast["weather_code"], UNKNOWN_WEATHER)
            forecast.append(daily_forecast)
        return current, forecast
