import os
import secrets
from datetime import date

from dotenv import load_dotenv
from flask import Flask, abort, redirect, render_template, url_for
from flask_bootstrap import Bootstrap5
from flask_ckeditor import CKEditor, CKEditorField
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect, FlaskForm
from sqlalchemy import String, Text, inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired, Length, Regexp

from HtmlSanitiser import sanitise_html
from sample_posts import sample_posts

print("Day 67 - 100 Days of Code.")
print("Welcome to RESTful Blog Website.")

load_dotenv()


class Base(DeclarativeBase):
    """Base class for the database model."""


app = Flask(__name__)
# Set FLASK_SECRET_KEY as an environment variable. The random fallback is for development and changes at every start.
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///posts.db"
app.config["CKEDITOR_SERVE_LOCAL"] = True

Bootstrap5(app)
CKEditor(app)
CSRFProtect(app)
db = SQLAlchemy(app=app, model_class=Base)


class BlogPost(db.Model):
    """Database model for a single blog post."""
    __tablename__ = "blog_posts"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(250), unique=True)
    subtitle: Mapped[str] = mapped_column(String(250))
    date: Mapped[str] = mapped_column(String(50))
    body: Mapped[str] = mapped_column(Text)
    author: Mapped[str] = mapped_column(String(100))
    img_url: Mapped[str] = mapped_column(String(500))


class CreatePostForm(FlaskForm):
    """Form used to create and edit a blog post."""
    title = StringField(label="Blog Post Title", validators=[DataRequired(), Length(max=250)])
    subtitle = StringField(label="Subtitle", validators=[DataRequired(), Length(max=250)])
    author = StringField(label="Your Name", validators=[DataRequired(), Length(max=100)])
    # Quotes and brackets are refused, because the address is placed inside the page's CSS.
    img_url = StringField(label="Blog Image URL", validators=[
        DataRequired(),
        Length(max=500),
        Regexp(r"^(https?://|/static/)[^\s'\"()\\<>]+$",
               message="Enter an image address that starts with https:// or /static/.")
    ])
    # The filter cleans the body before it is validated, stored or shown in the editor.
    body = CKEditorField(label="Blog Content", validators=[DataRequired()], filters=[sanitise_html])
    submit = SubmitField(label="Submit Post")


# The sample posts are added only when the blog is started for the first time.
with app.app_context():
    if not inspect(db.engine).has_table("blog_posts"):
        db.create_all()
        for sample_post in sample_posts:
            db.session.add(BlogPost(**sample_post))
        db.session.commit()


def get_requested_post(post_id):
    """Fetches a blog post, and stops with a 404 error when it does not exist."""
    try:
        return db.get_or_404(BlogPost, post_id)
    except OverflowError:
        # The ID is too large for SQLite, so no blog post can have it.
        abort(404)


def is_post_saved(form):
    """Saves the changes, or adds an error to the form when the title is already in use."""
    try:
        db.session.commit()
        return True
    except IntegrityError:
        db.session.rollback()
        form.title.errors.append("A post with this title already exists.")
        return False


@app.route('/')
def get_all_posts():
    """Renders the homepage with all the blog posts, newest first."""
    posts = db.session.scalars(db.select(BlogPost).order_by(BlogPost.id.desc())).all()
    return render_template(template_name_or_list="index.html", all_posts=posts)


@app.route("/about")
def about():
    """Renders the "About" page."""
    return render_template(template_name_or_list="about.html")


@app.route("/contact")
def contact():
    """Renders the "Contact" page."""
    return render_template(template_name_or_list="contact.html")


@app.route("/post/<int:post_id>")
def show_post(post_id):
    """Renders a specific blog post based on its ID."""
    requested_post = get_requested_post(post_id)
    return render_template(template_name_or_list="post.html", post=requested_post)


@app.route("/new-post", methods=["GET", "POST"])
def add_new_post():
    """Renders the form for a new blog post and saves the post when the form is valid."""
    form = CreatePostForm()
    if form.validate_on_submit():
        new_post = BlogPost(
            title=form.title.data,
            subtitle=form.subtitle.data,
            author=form.author.data,
            img_url=form.img_url.data,
            body=form.body.data,
            date=date.today().strftime("%B %d, %Y")
        )
        db.session.add(new_post)
        if is_post_saved(form):
            return redirect(url_for("get_all_posts"))
    return render_template(template_name_or_list="make-post.html", form=form, heading="New Post")


@app.route("/edit-post/<int:post_id>", methods=["GET", "POST"])
def edit_post(post_id):
    """Renders the form filled with an existing blog post and saves the changes. The original date is kept."""
    post = get_requested_post(post_id)
    form = CreatePostForm(obj=post)
    if form.validate_on_submit():
        post.title = form.title.data
        post.subtitle = form.subtitle.data
        post.author = form.author.data
        post.img_url = form.img_url.data
        post.body = form.body.data
        if is_post_saved(form):
            return redirect(url_for("show_post", post_id=post_id))
    return render_template(template_name_or_list="make-post.html", form=form, heading="Edit Post")


@app.route("/delete/<int:post_id>", methods=["POST"])
def delete_post(post_id):
    """Deletes a blog post. Only POST is accepted, so that a link cannot delete a post by accident."""
    post = get_requested_post(post_id)
    db.session.delete(post)
    db.session.commit()
    return redirect(url_for("get_all_posts"))


if __name__ == "__main__":
    app.run(port=5000)
