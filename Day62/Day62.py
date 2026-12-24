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

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex()
bootstrap = Bootstrap5(app)

print("Day 62 - 100 Days of Code.")
print("Welcome to Coffee & Wifi.")


class CafeForm(FlaskForm):
    """Form to add a new cafe."""
    cafe_name = StringField(label="Cafe name", validators=[DataRequired()])
    # The URL validator accepts any scheme, so links such as "javascript://" are rejected separately.
    location_url = URLField(label="Cafe location on Google Maps (URL)", validators=[
        DataRequired(),
        URL(),
        Regexp(regex=r"^https?://", message="The URL must start with http:// or https://.")
    ])
    opening_time = TimeField(label="Opening time", validators=[InputRequired()])
    closing_time = TimeField(label="Closing time", validators=[InputRequired()])
    coffee_rating = SelectField(label="Coffee rating", choices=["☕", "☕☕", "☕☕☕", "☕☕☕☕", "☕☕☕☕☕"])
    wifi_rating = SelectField(label="Wifi strength rating",
                              choices=["✘", "💪", "💪💪", "💪💪💪", "💪💪💪💪", "💪💪💪💪💪"])
    power_rating = SelectField(label="Power socket availability",
                               choices=["✘", "🔌", "🔌🔌", "🔌🔌🔌", "🔌🔌🔌🔌", "🔌🔌🔌🔌🔌"])
    submit = SubmitField(label="Submit")


def append_cafe(cafe_details):
    """Adds a cafe to the end of the CSV file."""
    with open(file=CAFE_DATA_FILE, mode="r+", encoding="utf-8", newline="") as cafe_data:
        existing_data = cafe_data.read()
        # Without this check, the new cafe could be joined to the last row.
        if existing_data and not existing_data.endswith("\n"):
            cafe_data.write("\n")
        csv.writer(cafe_data, lineterminator="\n").writerow(cafe_details)


@app.route("/")
def home():
    """Renders the home page."""
    return render_template(template_name_or_list="index.html")


@app.route("/cafes")
def show_cafes():
    """Renders a table of all the cafes in the CSV file."""
    with open(file=CAFE_DATA_FILE, mode="r", encoding="utf-8", newline="") as cafe_data:
        cafes = list(csv.DictReader(cafe_data))
    return render_template(template_name_or_list="cafes.html", cafes=cafes)


@app.route("/add", methods=["GET", "POST"])
def add_cafe():
    """Renders the form for a new cafe and saves the cafe once the form is valid."""
    cafe_form = CafeForm()
    if cafe_form.validate_on_submit():
        append_cafe([
            cafe_form.cafe_name.data,
            cafe_form.location_url.data,
            cafe_form.opening_time.data.strftime("%I:%M %p"),
            cafe_form.closing_time.data.strftime("%I:%M %p"),
            cafe_form.coffee_rating.data,
            cafe_form.wifi_rating.data,
            cafe_form.power_rating.data
        ])
        return redirect(url_for("show_cafes"))
    return render_template(template_name_or_list="add.html", form=cafe_form)


if __name__ == "__main__":
    app.run(port=5000)
