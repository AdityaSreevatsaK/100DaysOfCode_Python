import requests
from flask import Flask, redirect, render_template, request, url_for
from flask_bootstrap import Bootstrap5

from WeatherManager import WeatherManager

MAXIMUM_NAME_LENGTH = 100

print("Day 96 - 100 Days of Code.")
print("Welcome to Weather Website.")

app = Flask(__name__)
app.config["BOOTSTRAP_SERVE_LOCAL"] = True
Bootstrap5(app)
weather_manager = WeatherManager()


def render_error(message, status_code):
    """
    Renders the home page with an error message.

    Args:
        message (str): Explanation of what went wrong.
        status_code (int): HTTP status code of the response.

    Returns:
        tuple[str, int]: Rendered HTML template for the home page, and its status code.
    """
    return render_template(template_name_or_list="index.html", error_message=message), status_code


@app.errorhandler(requests.RequestException)
def handle_weather_service_error(error):
    """
    Explains why the weather service could not be used, instead of showing a server error.

    Args:
        error (RequestException): The error raised while contacting Open-Meteo.

    Returns:
        tuple[str, int]: Rendered HTML template for the home page, and its status code.
    """
    if isinstance(error, requests.Timeout):
        return render_error(message="The weather service took too long to respond. Please try again.", status_code=504)
    if isinstance(error, requests.ConnectionError):
        return render_error(message="Could not connect to the weather service. Check your internet connection.",
                            status_code=502)
    return render_error(message="The weather service returned an error. Please try again later.", status_code=502)


@app.route("/")
def home():
    """
    Renders the home page with the search box.

    Returns:
        str: Rendered HTML template for the home page.
    """
    return render_template(template_name_or_list="index.html")


@app.route("/search")
def search_city():
    """
    Searches for the city given in the "city" query parameter.

    Returns:
        str | Response: Rendered HTML template to choose between several cities, a redirect to the weather
        page if only one city matches, or the home page with an error.
    """
    city_name = request.args.get("city", "").strip()
    if not city_name or len(city_name) > MAXIMUM_NAME_LENGTH:
        return render_error(message=f"Enter a city name of up to {MAXIMUM_NAME_LENGTH} characters.", status_code=400)

    cities = weather_manager.find_cities(city_name=city_name)
    if not cities:
        return render_error(message=f"No city called \"{city_name}\" was found. Check the spelling.", status_code=404)
    if len(cities) == 1:
        return redirect(url_for("show_weather", **cities[0]))
    return render_template(template_name_or_list="cities.html", cities=cities, city_name=city_name)


@app.route("/weather")
def show_weather():
    """
    Renders the weather of the place given in the "latitude", "longitude" and "label" query parameters.

    Returns:
        str: Rendered HTML template for the weather page, or the home page with an error.
    """
    latitude = request.args.get("latitude", type=float)
    longitude = request.args.get("longitude", type=float)
    if latitude is None or longitude is None or not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
        return render_error(message="That location is not valid. Please search for a city.", status_code=400)

    current, forecast = weather_manager.get_weather(latitude=latitude, longitude=longitude)
    return render_template(
        template_name_or_list="weather.html",
        label=request.args.get("label") or f"{latitude}, {longitude}",
        current=current,
        forecast=forecast,
    )


if __name__ == "__main__":
    app.run(port=5000)
