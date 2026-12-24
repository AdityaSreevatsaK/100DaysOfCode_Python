from datetime import date

import requests
from flask import Flask, redirect, render_template, request, url_for
from flask_bootstrap import Bootstrap5

from weather_code_data import UNKNOWN_WEATHER, WEATHER_CODES

geocoding_api_url = "https://geocoding-api.open-meteo.com/v1/search"
forecast_api_url = "https://api.open-meteo.com/v1/forecast"

print("Day 96 - 100 Days of Code.")
print("Welcome to Weather Website.")

app = Flask(__name__)
app.config["BOOTSTRAP_SERVE_LOCAL"] = True
Bootstrap5(app)


def find_cities(city_name):
    """Finds up to ten cities that match a name, with the label, latitude and longitude of each."""
    parameters = {"name": city_name, "count": 10, "language": "en", "format": "json"}
    response = requests.get(url=geocoding_api_url, params=parameters, timeout=10)
    response.raise_for_status()

    cities = []
    # Open-Meteo leaves out "results" when there is no match.
    for city in response.json().get("results", []):
        label = city["name"]
        if city.get("admin1"):
            label += f", {city['admin1']}"
        if city.get("country"):
            label += f", {city['country']}"
        cities.append({"label": label, "latitude": city["latitude"], "longitude": city["longitude"]})
    return cities


def get_weather(latitude, longitude):
    """Fetches the current conditions of a place and its forecast for the next 7 days."""
    parameters = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,apparent_temperature,relative_humidity_2m,precipitation,wind_speed_10m,weather_code",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
        "forecast_days": 7,
        "timezone": "auto",
    }
    response = requests.get(url=forecast_api_url, params=parameters, timeout=10)
    response.raise_for_status()
    weather_data = response.json()

    current = weather_data["current"]
    current["weather"] = WEATHER_CODES.get(current["weather_code"], UNKNOWN_WEATHER)

    # The API returns one list per field, so regroup the values by day.
    daily = weather_data["daily"]
    forecast = []
    for index, day in enumerate(daily["time"]):
        forecast.append({
            "date": date.fromisoformat(day),
            "weather": WEATHER_CODES.get(daily["weather_code"][index], UNKNOWN_WEATHER),
            "temperature_2m_max": daily["temperature_2m_max"][index],
            "temperature_2m_min": daily["temperature_2m_min"][index],
            "precipitation_probability_max": daily["precipitation_probability_max"][index],
        })
    return current, forecast


def render_error(message, status_code):
    """Renders the home page with an error message."""
    return render_template(template_name_or_list="index.html", error_message=message), status_code


@app.errorhandler(requests.RequestException)
def handle_weather_service_error(error):
    """Explains why the weather service could not be used, instead of showing a server error."""
    if isinstance(error, requests.Timeout):
        return render_error(message="The weather service took too long to respond. Please try again.", status_code=504)
    elif isinstance(error, requests.ConnectionError):
        return render_error(message="Could not connect to the weather service. Check your internet connection.",
                            status_code=502)
    else:
        return render_error(message="The weather service returned an error. Please try again later.", status_code=502)


@app.route("/")
def home():
    """Renders the home page with the search box."""
    return render_template(template_name_or_list="index.html")


@app.route("/search")
def search_city():
    """Shows the weather if only one city matches the search, or a list to choose from if several do."""
    city_name = request.args.get("city", "").strip()
    if not city_name or len(city_name) > 100:
        return render_error(message="Enter a city name of up to 100 characters.", status_code=400)

    cities = find_cities(city_name)
    if len(cities) == 0:
        return render_error(message=f"No city called \"{city_name}\" was found. Check the spelling.", status_code=404)
    elif len(cities) == 1:
        return redirect(url_for("show_weather", **cities[0]))
    else:
        return render_template(template_name_or_list="cities.html", cities=cities, city_name=city_name)


@app.route("/weather")
def show_weather():
    """Renders the weather of the place given by the latitude, longitude and label in the URL."""
    latitude = request.args.get("latitude", type=float)
    longitude = request.args.get("longitude", type=float)
    if latitude is None or longitude is None or not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
        return render_error(message="That location is not valid. Please search for a city.", status_code=400)

    label = request.args.get("label") or f"{latitude}, {longitude}"
    current, forecast = get_weather(latitude=latitude, longitude=longitude)
    return render_template(template_name_or_list="weather.html", label=label, current=current, forecast=forecast)


if __name__ == "__main__":
    app.run(port=5000)
