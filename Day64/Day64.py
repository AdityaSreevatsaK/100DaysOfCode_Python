import os
import secrets
from typing import Optional

from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, url_for
from flask_bootstrap import Bootstrap5
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect, FlaskForm
from sqlalchemy import Float, String, Text, inspect
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from wtforms import FloatField, StringField, SubmitField
from wtforms.validators import DataRequired, InputRequired, Length, NumberRange

from MovieSearch import MovieSearch, MovieSearchError

# Get a free key from https://www.themoviedb.org/settings/api and save it as TMDB_API_KEY in a .env file.
load_dotenv()

MAXIMUM_TEXT_LENGTH = 250
# SQLite cannot store a larger whole number, so a larger ID is never in the database.
MAXIMUM_ID = 2 ** 63 - 1
LOWEST_RATING = 0
HIGHEST_RATING = 10


class Base(DeclarativeBase):
    """
    Base class for the database models.
    """


app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex()
# Flask-SQLAlchemy creates this file in the "instance" folder.
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///movies.db"
bootstrap = Bootstrap5(app)
# Protects the delete and select buttons too, as they are plain HTML forms.
csrf = CSRFProtect(app)
db = SQLAlchemy(model_class=Base)
db.init_app(app)
movie_search = MovieSearch()

print("Day 64 - 100 Days of Code.")
print("Welcome to My Top 10 Movies.")


class Movie(db.Model):
    """
    A film on the list. The rating and review stay empty until the user adds them.
    """
    id: Mapped[int] = mapped_column(primary_key=True)
    tmdb_id: Mapped[Optional[int]] = mapped_column(unique=True)
    title: Mapped[str] = mapped_column(String(MAXIMUM_TEXT_LENGTH))
    year: Mapped[Optional[int]]
    description: Mapped[str] = mapped_column(Text)
    rating: Mapped[Optional[float]] = mapped_column(Float)
    review: Mapped[Optional[str]] = mapped_column(String(MAXIMUM_TEXT_LENGTH))
    image_url: Mapped[Optional[str]] = mapped_column(String(MAXIMUM_TEXT_LENGTH))


class EditMovieForm(FlaskForm):
    """
    Form to change the rating and review of a film.
    """
    rating = FloatField(label=f"Your rating (from {LOWEST_RATING} to {HIGHEST_RATING})", validators=[
        InputRequired(),
        NumberRange(min=LOWEST_RATING, max=HIGHEST_RATING)
    ])
    review = StringField(label="Your review", validators=[DataRequired(), Length(max=MAXIMUM_TEXT_LENGTH)])
    submit = SubmitField(label="Save")


class AddMovieForm(FlaskForm):
    """
    Form to search for a film by its title.
    """
    title = StringField(label="Movie title", validators=[DataRequired(), Length(max=MAXIMUM_TEXT_LENGTH)])
    submit = SubmitField(label="Search")


def create_database():
    """
    Creates the database on the first run and adds one film to start the list.
    """
    if inspect(db.engine).has_table(Movie.__tablename__):
        return
    db.create_all()
    db.session.add(Movie(
        title="The Shawshank Redemption",
        year=1994,
        description="A banker jailed for a crime he denies finds friendship, patience and a quiet plan for freedom.",
        rating=9.5,
        review="Slow, warm and hopeful. The ending earns every minute."
    ))
    db.session.commit()


with app.app_context():
    create_database()


@app.route("/")
def home():
    """
    Renders the home page with the films in order of ranking.

    Returns:
        str: Rendered HTML template for the home page with the highest rated film first and unrated films last.
    """
    ranked_movies = db.session.scalars(
        db.select(Movie).order_by(Movie.rating.desc().nulls_last(), Movie.title)
    ).all()
    return render_template(template_name_or_list="index.html", movies=ranked_movies)


@app.route("/add", methods=["GET", "POST"])
def add_movie():
    """
    Renders the search form, and the matching films once a title is submitted.

    Returns:
        str: Rendered HTML template for the search form, or for the list of matching films.
    """
    search_form = AddMovieForm()
    if search_form.validate_on_submit():
        try:
            matching_movies = movie_search.search_by_title(search_form.title.data)
        except MovieSearchError as error:
            flash(str(error), category="danger")
        else:
            if matching_movies:
                return render_template(template_name_or_list="select.html", movies=matching_movies)
            flash("No movies found with that title. Check the spelling and try again.", category="warning")
    return render_template(template_name_or_list="add.html", form=search_form)


@app.route("/select/<int:tmdb_id>", methods=["POST"])
def select_movie(tmdb_id):
    """
    Saves the chosen film, unless it is already on the list.

    Args:
        tmdb_id (int): The ID of the chosen film on TMDB.

    Returns:
        Response: A redirect to the edit page of the film, or to the search form if TMDB fails.
    """
    chosen_movie = None
    if tmdb_id <= MAXIMUM_ID:
        chosen_movie = db.session.scalar(db.select(Movie).filter_by(tmdb_id=tmdb_id))
    if chosen_movie is None:
        try:
            chosen_movie = Movie(**movie_search.find_by_id(tmdb_id))
        except MovieSearchError as error:
            flash(str(error), category="danger")
            return redirect(url_for("add_movie"))
        db.session.add(chosen_movie)
        db.session.commit()
    return redirect(url_for("edit_movie", movie_id=chosen_movie.id))


@app.route(f"/edit/<int(max={MAXIMUM_ID}):movie_id>", methods=["GET", "POST"])
def edit_movie(movie_id):
    """
    Renders the form to rate and review a film and saves the changes once the form is valid.

    Args:
        movie_id (int): The ID of the film to edit.

    Returns:
        str | Response: Rendered HTML template for the form, or a redirect to the home page after saving.
    """
    requested_movie = db.get_or_404(Movie, movie_id)
    movie_form = EditMovieForm(obj=requested_movie)
    if movie_form.validate_on_submit():
        requested_movie.rating = movie_form.rating.data
        requested_movie.review = movie_form.review.data
        db.session.commit()
        return redirect(url_for("home"))
    return render_template(template_name_or_list="edit.html", form=movie_form, movie=requested_movie)


@app.route(f"/delete/<int(max={MAXIMUM_ID}):movie_id>", methods=["POST"])
def delete_movie(movie_id):
    """
    Deletes a film from the list.

    Args:
        movie_id (int): The ID of the film to delete.

    Returns:
        Response: A redirect to the home page.
    """
    requested_movie = db.get_or_404(Movie, movie_id)
    db.session.delete(requested_movie)
    db.session.commit()
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(port=5000)
