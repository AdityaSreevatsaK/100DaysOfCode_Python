import os
import re
import secrets

from dotenv import load_dotenv
from flask import Flask, abort, jsonify, render_template, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import String, func, inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from werkzeug.exceptions import HTTPException

from cafe_data import CAFES

load_dotenv()

# TopSecretAPIKey is the demo key published in the course. Set CAFE_API_KEY to use your own.
API_KEY = os.environ.get("CAFE_API_KEY") or "TopSecretAPIKey"
# The largest integer SQLite can store. Looking up a higher ID raises an OverflowError.
MAXIMUM_ID = 2 ** 63 - 1

print("Day 66 - 100 Days of Code.")
print("Welcome to Cafe REST API.")


class Base(DeclarativeBase):
    """Base class for the database models."""


app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///cafes.db"
# Keep the fields in the order of the model and show the currency symbol as it is.
app.json.sort_keys = False
app.json.ensure_ascii = False
db = SQLAlchemy(app=app, model_class=Base)


class Cafe(db.Model):
    """A cafe and its facilities. Names and locations ignore upper and lower case when compared."""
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
        """Converts the cafe to a dictionary so that it can be returned as JSON."""
        return {column.name: getattr(self, column.name) for column in self.__table__.columns}


with app.app_context():
    # The first run creates the database and adds the sample cafes.
    if not inspect(db.engine).has_table("cafe"):
        db.create_all()
        db.session.add_all(Cafe(**cafe) for cafe in CAFES)
        db.session.commit()


def find_cafe(cafe_id):
    """Finds a cafe by its ID, or stops with a 404 error if there is none."""
    cafe = None
    if cafe_id <= MAXIMUM_ID:
        cafe = db.session.get(Cafe, cafe_id)
    if cafe is None:
        abort(404, description="Sorry, a cafe with that ID was not found.")
    return cafe


def format_price(price):
    """Returns the price with the currency symbol, or None if it is not a valid price."""
    price_match = re.fullmatch(r"₹?([0-9]{1,5}(\.[0-9]{1,2})?)", price.strip())
    return f"₹{price_match.group(1)}" if price_match else None


def validate_cafe(form_data):
    """Checks a new cafe. Returns its details, and an error message for each invalid field."""
    cafe_details = {}
    errors = {}

    maximum_lengths = {"name": 100, "map_url": 500, "img_url": 500, "location": 100, "seats": 50}
    for field, maximum_length in maximum_lengths.items():
        value = form_data.get(field, "").strip()
        if not value:
            errors[field] = "This field is required."
        elif len(value) > maximum_length:
            errors[field] = f"Use {maximum_length} characters or fewer."
        elif field in ("map_url", "img_url") and not re.fullmatch(r"https?://[^\s/]+\S*", value):
            errors[field] = "Enter a full URL starting with http:// or https://."
        cafe_details[field] = value

    for field in ("has_toilet", "has_wifi", "has_sockets", "can_take_calls"):
        value = form_data.get(field, "false").strip().lower()
        if value not in ("true", "yes", "1", "false", "no", "0"):
            errors[field] = "Use true or false."
        cafe_details[field] = value in ("true", "yes", "1")

    coffee_price = form_data.get("coffee_price", "").strip()
    cafe_details["coffee_price"] = format_price(coffee_price)
    if coffee_price and cafe_details["coffee_price"] is None:
        errors["coffee_price"] = "Enter a price such as 180 or 180.50."

    return cafe_details, errors


@app.errorhandler(HTTPException)
def handle_http_error(error):
    """Returns every error, such as an unknown URL, as JSON instead of HTML."""
    return jsonify(error={error.name: error.description}), error.code


@app.route("/")
def home():
    """Renders the home page, which documents the endpoints of the API."""
    return render_template(template_name_or_list="index.html")


@app.route("/random")
def get_random_cafe():
    """Returns a random cafe."""
    random_cafe = db.session.scalar(db.select(Cafe).order_by(func.random()).limit(1))
    if random_cafe is None:
        abort(404, description="There are no cafes in the database.")
    return jsonify(cafe=random_cafe.to_dict())


@app.route("/all")
def get_all_cafes():
    """Returns all the cafes, sorted by name."""
    all_cafes = db.session.scalars(db.select(Cafe).order_by(Cafe.name))
    return jsonify(cafes=[cafe.to_dict() for cafe in all_cafes])


@app.route("/search")
def search_cafes():
    """Returns the cafes at the location given in the "loc" query parameter."""
    location = request.args.get("loc", "").strip()
    if not location:
        abort(400, description="Provide a location, for example /search?loc=Indiranagar.")

    matching_cafes = db.session.scalars(
        db.select(Cafe).where(Cafe.location == location).order_by(Cafe.name)
    ).all()
    if not matching_cafes:
        abort(404, description="Sorry, we don't have a cafe at that location.")
    return jsonify(cafes=[cafe.to_dict() for cafe in matching_cafes])


@app.route("/add", methods=["POST"])
def add_cafe():
    """Adds a new cafe from the form fields sent with the request."""
    cafe_details, errors = validate_cafe(form_data=request.form)
    if errors:
        return jsonify(error={"Bad Request": "Some fields are missing or invalid.", "fields": errors}), 400

    new_cafe = Cafe(**cafe_details)
    db.session.add(new_cafe)
    try:
        db.session.commit()
    except IntegrityError:
        # The name is the only unique field, and every other field has been checked already.
        db.session.rollback()
        abort(409, description="A cafe with that name already exists.")
    return jsonify(response={"success": "Successfully added the new cafe."}, cafe=new_cafe.to_dict()), 201


@app.route("/update-price/<int:cafe_id>", methods=["PATCH"])
def update_price(cafe_id):
    """Updates the coffee price of a cafe to the "new_price" query parameter."""
    cafe = find_cafe(cafe_id)
    new_price = format_price(request.args.get("new_price", ""))
    if new_price is None:
        abort(400, description="Provide a new_price such as 180 or 180.50.")

    cafe.coffee_price = new_price
    db.session.commit()
    return jsonify(response={"success": "Successfully updated the price."}, cafe=cafe.to_dict())


@app.route("/report-closed/<int:cafe_id>", methods=["DELETE"])
def delete_cafe(cafe_id):
    """Deletes a cafe that has closed. The "api-key" query parameter must match the API key."""
    entered_key = request.args.get("api-key", "")
    if not secrets.compare_digest(entered_key.encode(), API_KEY.encode()):
        abort(403, description="Sorry, that's not allowed. Make sure you have the correct api-key.")

    db.session.delete(find_cafe(cafe_id))
    db.session.commit()
    return jsonify(response={"success": "Successfully deleted the cafe."})


if __name__ == "__main__":
    app.run(port=5000)
