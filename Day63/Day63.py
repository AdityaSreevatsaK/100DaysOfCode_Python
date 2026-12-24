import os
import secrets

from flask import Flask, flash, redirect, render_template, url_for
from flask_bootstrap import Bootstrap5
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect, FlaskForm
from sqlalchemy import Float, String
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from wtforms import FloatField, StringField, SubmitField
from wtforms.validators import DataRequired, InputRequired, Length, NumberRange

MAXIMUM_TEXT_LENGTH = 250
# SQLite cannot store a larger whole number, so a larger ID is never in the database.
MAXIMUM_ID = 2 ** 63 - 1
LOWEST_RATING = 0
HIGHEST_RATING = 10
RATING_LABEL = f"Rating (from {LOWEST_RATING} to {HIGHEST_RATING})"
RATING_VALIDATORS = [InputRequired(), NumberRange(min=LOWEST_RATING, max=HIGHEST_RATING)]


class Base(DeclarativeBase):
    """
    Base class for the database models.
    """


app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex()
# Flask-SQLAlchemy creates this file in the "instance" folder.
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///books-collection.db"
bootstrap = Bootstrap5(app)
# Protects the delete buttons too, as they are plain HTML forms.
csrf = CSRFProtect(app)
db = SQLAlchemy(model_class=Base)
db.init_app(app)

print("Day 63 - 100 Days of Code.")
print("Welcome to Virtual Bookshelf.")


class Book(db.Model):
    """
    A book on the shelf.
    """
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(MAXIMUM_TEXT_LENGTH), unique=True)
    author: Mapped[str] = mapped_column(String(MAXIMUM_TEXT_LENGTH))
    rating: Mapped[float] = mapped_column(Float)


class EditRatingForm(FlaskForm):
    """
    Form to change the rating of a book.
    """
    rating = FloatField(label=RATING_LABEL, validators=RATING_VALIDATORS)
    submit = SubmitField(label="Save Rating")


class AddBookForm(FlaskForm):
    """
    Form to add a new book.
    """
    title = StringField(label="Book name", validators=[DataRequired(), Length(max=MAXIMUM_TEXT_LENGTH)])
    author = StringField(label="Book author", validators=[DataRequired(), Length(max=MAXIMUM_TEXT_LENGTH)])
    rating = FloatField(label=RATING_LABEL, validators=RATING_VALIDATORS)
    submit = SubmitField(label="Add Book")


with app.app_context():
    db.create_all()


@app.route("/")
def home():
    """
    Renders the home page with all the books on the shelf.

    Returns:
        str: Rendered HTML template for the home page with the books sorted by title.
    """
    all_books = db.session.scalars(db.select(Book).order_by(Book.title)).all()
    return render_template(template_name_or_list="index.html", all_books=all_books)


@app.route("/add", methods=["GET", "POST"])
def add_book():
    """
    Renders the form for a new book and saves the book once the form is valid.

    Returns:
        str | Response: Rendered HTML template for the form, or a redirect to the home page after saving.
    """
    book_form = AddBookForm()
    if book_form.validate_on_submit():
        new_book = Book(title=book_form.title.data, author=book_form.author.data, rating=book_form.rating.data)
        db.session.add(new_book)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash("That book is already on your shelf.", category="warning")
        else:
            return redirect(url_for("home"))
    return render_template(template_name_or_list="add.html", form=book_form)


@app.route(f"/edit/<int(max={MAXIMUM_ID}):book_id>", methods=["GET", "POST"])
def edit_rating(book_id):
    """
    Renders the form to change a rating and saves the new rating once the form is valid.

    Args:
        book_id (int): The ID of the book to edit.

    Returns:
        str | Response: Rendered HTML template for the form, or a redirect to the home page after saving.
    """
    requested_book = db.get_or_404(Book, book_id)
    rating_form = EditRatingForm(obj=requested_book)
    if rating_form.validate_on_submit():
        requested_book.rating = rating_form.rating.data
        db.session.commit()
        return redirect(url_for("home"))
    return render_template(template_name_or_list="edit.html", form=rating_form, book=requested_book)


@app.route(f"/delete/<int(max={MAXIMUM_ID}):book_id>", methods=["POST"])
def delete_book(book_id):
    """
    Deletes a book from the shelf.

    Args:
        book_id (int): The ID of the book to delete.

    Returns:
        Response: A redirect to the home page.
    """
    requested_book = db.get_or_404(Book, book_id)
    db.session.delete(requested_book)
    db.session.commit()
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(port=5000)
