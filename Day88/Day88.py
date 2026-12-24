import os
import secrets

from dotenv import load_dotenv
from flask import Flask, abort, flash, redirect, render_template, request, url_for
from flask_bootstrap import Bootstrap5
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect
from sqlalchemy import String, inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from cafe_data import CAFES
from CafeForm import CafeForm

load_dotenv()

# Columns of the facilities mapped to their label and Bootstrap icon.
FACILITIES = {
    "has_wifi": {"label": "Wi-Fi", "icon": "wifi"},
    "has_sockets": {"label": "Sockets", "icon": "plug"},
    "has_toilet": {"label": "Toilet", "icon": "badge-wc"},
    "can_take_calls": {"label": "Calls", "icon": "telephone"},
}
# The largest integer SQLite can store. Looking up a higher ID raises an OverflowError.
MAXIMUM_ID = 2 ** 63 - 1

print("Day 88 - 100 Days of Code.")
print("Welcome to Cafe and Wifi Website.")


class Base(DeclarativeBase):
    """
    Base class for the database models.
    """


app = Flask(__name__)
# Without a key in the environment, a new one is created on every run.
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///cafes.db"
app.config["BOOTSTRAP_SERVE_LOCAL"] = True
db = SQLAlchemy(app=app, model_class=Base)
Bootstrap5(app)
CSRFProtect(app)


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
    coffee_price: Mapped[int | None]


def create_database():
    """
    Creates the database and adds the sample cafes, only when the cafe table does not exist yet.
    """
    if not inspect(db.engine).has_table(Cafe.__tablename__):
        db.create_all()
        db.session.add_all(Cafe(**cafe) for cafe in CAFES)
        db.session.commit()


@app.route("/")
def home():
    """
    Renders the home page with the cafes that match the chosen location and facilities.

    Returns:
        str: Rendered HTML template for the home page.
    """
    chosen_location = request.args.get("location", "")
    chosen_facilities = [facility for facility in FACILITIES if request.args.get(facility)]

    cafe_query = db.select(Cafe).order_by(Cafe.name)
    if chosen_location:
        cafe_query = cafe_query.where(Cafe.location == chosen_location)
    for facility in chosen_facilities:
        cafe_query = cafe_query.where(getattr(Cafe, facility))

    return render_template(
        template_name_or_list="index.html",
        cafes=db.session.scalars(cafe_query).all(),
        locations=db.session.scalars(db.select(Cafe.location).distinct().order_by(Cafe.location)).all(),
        facilities=FACILITIES,
        chosen_location=chosen_location,
        chosen_facilities=chosen_facilities,
    )


@app.route("/add", methods=["GET", "POST"])
def add_cafe():
    """
    Renders the form to add a cafe, and saves the cafe once the form is valid.

    Returns:
        str | Response: Rendered HTML template for the form, or a redirect to the home page.
    """
    form = CafeForm()
    if form.validate_on_submit():
        new_cafe = Cafe()
        form.populate_obj(new_cafe)
        db.session.add(new_cafe)
        try:
            db.session.commit()
        except IntegrityError:
            # The name is the only unique field, and the form has checked every other field already.
            db.session.rollback()
            form.name.errors = ["A cafe with that name already exists."]
        else:
            flash(message=f"{new_cafe.name} has been added.", category="success")
            return redirect(url_for("home"))
    return render_template(template_name_or_list="add.html", form=form)


@app.route("/delete/<int:cafe_id>", methods=["POST"])
def delete_cafe(cafe_id):
    """
    Deletes a cafe.

    Args:
        cafe_id (int): The ID of the cafe to delete.

    Returns:
        Response: Redirect to the home page.
    """
    if cafe_id > MAXIMUM_ID:
        abort(404)
    cafe = db.get_or_404(Cafe, cafe_id)
    db.session.delete(cafe)
    db.session.commit()
    flash(message=f"{cafe.name} has been deleted.", category="success")
    return redirect(url_for("home"))


with app.app_context():
    create_database()

if __name__ == "__main__":
    app.run(port=5000)
