import csv
import os
import secrets
from pathlib import Path

from flask import Flask, redirect, render_template, url_for
from flask_bootstrap import Bootstrap5
from flask_wtf import FlaskForm
from wtforms import SelectField, StringField, SubmitField, TimeField, URLField
from wtforms.validators import DataRequired, InputRequired, Regexp, URL

CAFE_DATA_FILE = Path(__file__).parent / "cafe-data.csv"
TIME_FORMAT = "%I:%M %p"
HIGHEST_RATING = 5
NOT_AVAILABLE = "✘"

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex()
bootstrap = Bootstrap5(app)

print("Day 62 - 100 Days of Code.")
print("Welcome to Coffee & Wifi.")


def get_rating_choices(emoji):
    """
    Builds the choices of a rating field by repeating an emoji.

    Args:
        emoji (str): The emoji that stands for one point.

    Returns:
        list: Ratings from one emoji up to the highest rating.
    """
    return [emoji * points for points in range(1, HIGHEST_RATING + 1)]


class CafeForm(FlaskForm):
    """
    Form to add a new cafe.
    """
    cafe_name = StringField(label="Cafe name", validators=[DataRequired()])
    # The URL validator accepts any scheme, so links such as "javascript://" are rejected separately.
    location_url = URLField(label="Cafe location on Google Maps (URL)", validators=[
        DataRequired(),
        URL(),
        Regexp(regex=r"^https?://", message="The URL must start with http:// or https://.")
    ])
    opening_time = TimeField(label="Opening time", validators=[InputRequired()])
    closing_time = TimeField(label="Closing time", validators=[InputRequired()])
    coffee_rating = SelectField(label="Coffee rating", choices=get_rating_choices("☕"))
    wifi_rating = SelectField(label="Wifi strength rating", choices=[NOT_AVAILABLE] + get_rating_choices("💪"))
    power_rating = SelectField(label="Power socket availability", choices=[NOT_AVAILABLE] + get_rating_choices("🔌"))
    submit = SubmitField(label="Submit")


def read_cafes():
    """
    Reads all the cafes from the CSV file.

    Returns:
        list: A dictionary for each cafe, with the column headings as keys.
    """
    with open(file=CAFE_DATA_FILE, mode="r", encoding="utf-8", newline="") as cafe_data:
        return list(csv.DictReader(cafe_data))


def append_cafe(cafe_details):
    """
    Adds a cafe to the end of the CSV file.

    Args:
        cafe_details (list): The values of the new row, in the order of the column headings.
    """
    with open(file=CAFE_DATA_FILE, mode="r+", encoding="utf-8", newline="") as cafe_data:
        existing_data = cafe_data.read()
        # Without this check, the new cafe could be joined to the last row.
        if existing_data and not existing_data.endswith("\n"):
            cafe_data.write("\n")
        csv.writer(cafe_data, lineterminator="\n").writerow(cafe_details)


@app.route("/")
def home():
    """
    Renders the home page.

    Returns:
        str: Rendered HTML template for the home page.
    """
    return render_template(template_name_or_list="index.html")


@app.route("/cafes")
def show_cafes():
    """
    Renders a table of all the cafes.

    Returns:
        str: Rendered HTML template for the cafes page with the cafe data.
    """
    return render_template(template_name_or_list="cafes.html", cafes=read_cafes())


@app.route("/add", methods=["GET", "POST"])
def add_cafe():
    """
    Renders the form for a new cafe and saves the cafe once the form is valid.

    Returns:
        str | Response: Rendered HTML template for the form, or a redirect to the cafes page after saving.
    """
    cafe_form = CafeForm()
    if cafe_form.validate_on_submit():
        append_cafe([
            cafe_form.cafe_name.data,
            cafe_form.location_url.data,
            cafe_form.opening_time.data.strftime(TIME_FORMAT),
            cafe_form.closing_time.data.strftime(TIME_FORMAT),
            cafe_form.coffee_rating.data,
            cafe_form.wifi_rating.data,
            cafe_form.power_rating.data
        ])
        return redirect(url_for("show_cafes"))
    return render_template(template_name_or_list="add.html", form=cafe_form)


if __name__ == "__main__":
    app.run(port=5000)
