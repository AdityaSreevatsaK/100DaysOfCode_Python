import os
import re
import secrets
from http import HTTPStatus

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import String, func, inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from werkzeug.exceptions import HTTPException

from cafe_data import CAFES

load_dotenv()

# TopSecretAPIKey is the demo key published in the course. Set CAFE_API_KEY to use your own.
API_KEY = os.environ.get("CAFE_API_KEY") or "TopSecretAPIKey"
CURRENCY = "₹"
PRICE_PATTERN = rf"{CURRENCY}?([0-9]{{1,5}}(?:\.[0-9]{{1,2}})?)"
URL_PATTERN = r"https?://[^\s/]+\S*"
URL_FIELDS = ("map_url", "img_url")
MAXIMUM_LENGTHS = {"name": 100, "map_url": 500, "img_url": 500, "location": 100, "seats": 50}
FACILITIES = ("has_toilet", "has_wifi", "has_sockets", "can_take_calls")
BOOLEAN_VALUES = {"true": True, "yes": True, "1": True, "false": False, "no": False, "0": False}
# The largest integer SQLite can store. Looking up a higher ID raises an OverflowError.
MAXIMUM_ID = 2 ** 63 - 1

print("Day 66 - 100 Days of Code.")
print("Welcome to Cafe REST API.")


class Base(DeclarativeBase):
    """
    Base class for the database models.
    """


app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///cafes.db"
# Keep the fields in the order of the model and show the currency symbol as it is.
app.json.sort_keys = False
app.json.ensure_ascii = False
db = SQLAlchemy(app=app, model_class=Base)


class Cafe(db.Model):
    """
    A cafe along with the facilities it offers. Names and locations ignore upper and lower case when compared.
    """
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100, collation="NOCASE"), unique=True)
    map_url: Mapped[str] = mapped_column(String(500))
    img_url: Mapped[str] = mapped_column(String(500))
    location: Mapped[str] = mapped_column(String(100, collation="NOCASE"))
    seats: Mapped[str] = mapped_column(String(50))
    has_toilet: Mapped[bool]
    has_wifi: Mapped[bool]
    has_sockets: Mapped[bool]
    can_take_calls: Mapped[bool]
    coffee_price: Mapped[str | None] = mapped_column(String(20))

    def to_dict(self):
        """
        Converts the cafe to a dictionary so that it can be returned as JSON.

        Returns:
            dict: Column names of the cafe mapped to their values.
        """
        return {column.name: getattr(self, column.name) for column in self.__table__.columns}


def create_database():
    """
    Creates the database and adds the sample cafes, only when the cafe table does not exist yet.
    """
    if not inspect(db.engine).has_table(Cafe.__tablename__):
        db.create_all()
        db.session.add_all(Cafe(**cafe) for cafe in CAFES)
        db.session.commit()


def error_response(message, status_code, **details):
    """
    Builds a JSON error response.

    Args:
        message (str): Explanation of what went wrong.
        status_code (int): HTTP status code of the response.
        **details: Additional values to include in the error.

    Returns:
        tuple[Response, int]: JSON response with the error, and its status code.
    """
    return jsonify(error={HTTPStatus(status_code).phrase: message, **details}), status_code


def find_cafe(cafe_id):
    """
    Finds a cafe by its ID.

    Args:
        cafe_id (int): The ID of the cafe to find.

    Returns:
        Cafe | None: The cafe, or None if there is no cafe with that ID.
    """
    return db.session.get(Cafe, cafe_id) if cafe_id <= MAXIMUM_ID else None


def format_price(price):
    """
    Checks a coffee price and writes it in the format used in the database.

    Args:
        price (str): The price entered, with or without the currency symbol.

    Returns:
        str | None: The price with the currency symbol, or None if it is not a valid price.
    """
    price_match = re.fullmatch(PRICE_PATTERN, price.strip())
    return f"{CURRENCY}{price_match.group(1)}" if price_match else None


def validate_cafe(form_data):
    """
    Checks the details entered for a new cafe.

    Args:
        form_data (MultiDict): The form fields sent with the request.

    Returns:
        tuple[dict, dict]: The cleaned cafe details, and the error message of each invalid field.
    """
    cafe_details = {}
    errors = {}

    for field, maximum_length in MAXIMUM_LENGTHS.items():
        value = form_data.get(field, "").strip()
        if not value:
            errors[field] = "This field is required."
        elif len(value) > maximum_length:
            errors[field] = f"Use {maximum_length} characters or fewer."
        elif field in URL_FIELDS and not re.fullmatch(URL_PATTERN, value):
            errors[field] = "Enter a full URL starting with http:// or https://."
        cafe_details[field] = value

    for field in FACILITIES:
        value = form_data.get(field, "false").strip().lower()
        if value not in BOOLEAN_VALUES:
            errors[field] = "Use true or false."
        cafe_details[field] = BOOLEAN_VALUES.get(value)

    coffee_price = form_data.get("coffee_price", "").strip()
    cafe_details["coffee_price"] = format_price(coffee_price)
    if coffee_price and cafe_details["coffee_price"] is None:
        errors["coffee_price"] = "Enter a price such as 180 or 180.50."

    return cafe_details, errors


@app.errorhandler(HTTPException)
def handle_http_error(error):
    """
    Returns the errors raised by Flask, such as an unknown URL, as JSON instead of HTML.

    Args:
        error (HTTPException): The error raised while handling the request.

    Returns:
        tuple[Response, int]: JSON response with the error, and its status code.
    """
    return error_response(message=error.description, status_code=error.code)


@app.route("/")
def home():
    """
    Renders the home page, which documents the endpoints of the API.

    Returns:
        str: Rendered HTML template for the home page.
    """
    return render_template(template_name_or_list="index.html")


@app.route("/random")
def get_random_cafe():
    """
    Fetches a random cafe.

    Returns:
        Response: JSON response with one cafe, or an error if there are no cafes.
    """
    random_cafe = db.session.scalar(db.select(Cafe).order_by(func.random()).limit(1))
    if random_cafe is None:
        return error_response(message="There are no cafes in the database.", status_code=404)
    return jsonify(cafe=random_cafe.to_dict())


@app.route("/all")
def get_all_cafes():
    """
    Fetches all cafes in the order of their names.

    Returns:
        Response: JSON response with a list of cafes.
    """
    all_cafes = db.session.scalars(db.select(Cafe).order_by(Cafe.name))
    return jsonify(cafes=[cafe.to_dict() for cafe in all_cafes])


@app.route("/search")
def search_cafes():
    """
    Fetches the cafes at the location given in the "loc" query parameter.

    Returns:
        Response: JSON response with a list of cafes, or an error if none are found.
    """
    location = request.args.get("loc", "").strip()
    if not location:
        return error_response(message="Provide a location, for example /search?loc=Indiranagar.", status_code=400)

    matching_cafes = db.session.scalars(
        db.select(Cafe).where(Cafe.location == location).order_by(Cafe.name)
    ).all()
    if not matching_cafes:
        return error_response(message="Sorry, we don't have a cafe at that location.", status_code=404)
    return jsonify(cafes=[cafe.to_dict() for cafe in matching_cafes])


@app.route("/add", methods=["POST"])
def add_cafe():
    """
    Adds a new cafe from the form fields sent with the request.

    Returns:
        tuple[Response, int]: JSON response with the new cafe or an error, and its status code.
    """
    cafe_details, errors = validate_cafe(form_data=request.form)
    if errors:
        return error_response(message="Some fields are missing or invalid.", status_code=400, fields=errors)

    new_cafe = Cafe(**cafe_details)
    db.session.add(new_cafe)
    try:
        db.session.commit()
    except IntegrityError:
        # The name is the only unique field, and every other field has been checked already.
        db.session.rollback()
        return error_response(message="A cafe with that name already exists.", status_code=409)
    return jsonify(response={"success": "Successfully added the new cafe."}, cafe=new_cafe.to_dict()), 201


@app.route("/update-price/<int:cafe_id>", methods=["PATCH"])
def update_price(cafe_id):
    """
    Updates the coffee price of a cafe to the "new_price" query parameter.

    Args:
        cafe_id (int): The ID of the cafe to update.

    Returns:
        Response: JSON response with the updated cafe, or an error.
    """
    cafe = find_cafe(cafe_id=cafe_id)
    if cafe is None:
        return error_response(message="Sorry, a cafe with that ID was not found.", status_code=404)

    new_price = format_price(request.args.get("new_price", ""))
    if new_price is None:
        return error_response(message="Provide a new_price such as 180 or 180.50.", status_code=400)

    cafe.coffee_price = new_price
    db.session.commit()
    return jsonify(response={"success": "Successfully updated the price."}, cafe=cafe.to_dict())


@app.route("/report-closed/<int:cafe_id>", methods=["DELETE"])
def delete_cafe(cafe_id):
    """
    Deletes a cafe that has closed. The "api-key" query parameter must match the API key.

    Args:
        cafe_id (int): The ID of the cafe to delete.

    Returns:
        Response: JSON response with a success message, or an error.
    """
    entered_key = request.args.get("api-key", "")
    if not secrets.compare_digest(entered_key.encode(), API_KEY.encode()):
        return error_response(message="Sorry, that's not allowed. Make sure you have the correct api-key.",
                              status_code=403)

    cafe = find_cafe(cafe_id=cafe_id)
    if cafe is None:
        return error_response(message="Sorry, a cafe with that ID was not found.", status_code=404)

    db.session.delete(cafe)
    db.session.commit()
    return jsonify(response={"success": "Successfully deleted the cafe."})


with app.app_context():
    create_database()

if __name__ == "__main__":
    app.run(port=5000)
