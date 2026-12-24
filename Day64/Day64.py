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

# SQLite cannot store a larger whole number, so a larger ID is never in the database.
MAXIMUM_ID = 2 ** 63 - 1


class Base(DeclarativeBase):
    """Base class for the database models."""


app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex()
# Flask-SQLAlchemy creates this file in the "instance" folder.
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///movies.db"
bootstrap = Bootstrap5(app)
# Protects the delete and select buttons too, as they are plain HTML forms.
csrf = CSRFProtect(app)
db = SQLAlchemy(app=app, model_class=Base)
movie_search = MovieSearch()

print("Day 64 - 100 Days of Code.")
print("Welcome to My Top 10 Movies.")


class Movie(db.Model):
    """A film on the list. The rating and review stay empty until the user adds them."""
    id: Mapped[int] = mapped_column(primary_key=True)
    tmdb_id: Mapped[Optional[int]] = mapped_column(unique=True)
    title: Mapped[str] = mapped_column(String(250))
    year: Mapped[Optional[int]]
    description: Mapped[str] = mapped_column(Text)
    rating: Mapped[Optional[float]] = mapped_column(Float)
    review: Mapped[Optional[str]] = mapped_column(String(250))
    image_url: Mapped[Optional[str]] = mapped_column(String(250))


class EditMovieForm(FlaskForm):
    """Form to change the rating and review of a film."""
    rating = FloatField(label="Your rating (from 0 to 10)", validators=[InputRequired(), NumberRange(min=0, max=10)])
    review = StringField(label="Your review", validators=[DataRequired(), Length(max=250)])
    submit = SubmitField(label="Save")


class AddMovieForm(FlaskForm):
    """Form to search for a film by its title."""
    title = StringField(label="Movie title", validators=[DataRequired(), Length(max=250)])
    submit = SubmitField(label="Search")


with app.app_context():
    # The first run creates the database and adds one film to start the list.
    if not inspect(db.engine).has_table("movie"):
        db.create_all()
        db.session.add(Movie(
            title="The Shawshank Redemption",
            year=1994,
            description="A banker jailed for a crime he denies finds friendship, patience "
                        "and a quiet plan for freedom.",
            rating=9.5,
            review="Slow, warm and hopeful. The ending earns every minute."
        ))
        db.session.commit()


@app.route("/")
def home():
    """Renders the home page with the highest rated film first and unrated films last."""
    ranked_movies = db.session.scalars(
        db.select(Movie).order_by(Movie.rating.desc().nulls_last(), Movie.title)
    ).all()
    return render_template(template_name_or_list="index.html", movies=ranked_movies)


@app.route("/add", methods=["GET", "POST"])
def add_movie():
    """Renders the search form, and the matching films once a title is submitted."""
    search_form = AddMovieForm()
    if search_form.validate_on_submit():
        try:
            matching_movies = movie_search.search_by_title(search_form.title.data)
            if matching_movies:
                return render_template(template_name_or_list="select.html", movies=matching_movies)
            flash("No movies found with that title. Check the spelling and try again.", category="warning")
        except MovieSearchError as error:
            flash(str(error), category="danger")
    return render_template(template_name_or_list="add.html", form=search_form)


@app.route(f"/select/<int(max={MAXIMUM_ID}):tmdb_id>", methods=["POST"])
def select_movie(tmdb_id):
    """Saves the chosen film, unless it is already on the list, and opens its edit page."""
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
    """Renders the form to rate and review a film and saves the changes once the form is valid."""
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
    """Deletes a film from the list."""
    requested_movie = db.get_or_404(Movie, movie_id)
    db.session.delete(requested_movie)
    db.session.commit()
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(port=5000)
