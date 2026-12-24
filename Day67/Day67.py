import os
import secrets
from datetime import date

from dotenv import load_dotenv
from flask import Flask, abort, redirect, render_template, url_for
from flask_bootstrap import Bootstrap5
from flask_ckeditor import CKEditor
from flask_wtf.csrf import CSRFProtect
from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError

from BlogPost import BlogPost
from CreatePostForm import CreatePostForm
from Database import db
from sample_posts import sample_posts

DATE_FORMAT = "%B %d, %Y"

print("Day 67 - 100 Days of Code.")
print("Welcome to RESTful Blog Website.")

load_dotenv()

app = Flask(__name__)
# Set FLASK_SECRET_KEY as an environment variable. The random fallback is for development and changes at every start.
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///posts.db"
app.config["CKEDITOR_SERVE_LOCAL"] = True

Bootstrap5(app)
CKEditor(app)
CSRFProtect(app)
db.init_app(app)


def create_database():
    """
    Creates the database and adds the sample posts, only when the blog is started for the first time.
    """
    if not inspect(db.engine).has_table(BlogPost.__tablename__):
        db.create_all()
        db.session.add_all(BlogPost(**sample_post) for sample_post in sample_posts)
        db.session.commit()


def get_requested_post(post_id):
    """
    Fetches a blog post, and stops with a 404 error when it does not exist.

    Args:
        post_id (int): The ID of the blog post.

    Returns:
        BlogPost: The blog post.
    """
    try:
        return db.get_or_404(BlogPost, post_id)
    except OverflowError:
        # The ID is too large for SQLite, so no blog post can have it.
        abort(404)


def is_post_saved(form):
    """
    Saves the changes to the database and adds an error to the form when the title is already in use.

    Args:
        form (CreatePostForm): The submitted form.

    Returns:
        bool: True when the post was saved, otherwise False.
    """
    try:
        db.session.commit()
        return True
    except IntegrityError:
        db.session.rollback()
        form.title.errors.append("A post with this title already exists.")
        return False


with app.app_context():
    create_database()


@app.route('/')
def get_all_posts():
    """
    Fetches all blog posts from the database and renders the homepage.

    Returns:
        str: Rendered HTML template for the homepage with all blog posts, newest first.
    """
    posts = db.session.scalars(db.select(BlogPost).order_by(BlogPost.id.desc())).all()
    return render_template(template_name_or_list="index.html", all_posts=posts)


@app.route("/about")
def about():
    """
    Renders the "About" page.

    Returns:
        str: Rendered HTML template for the "About" page.
    """
    return render_template(template_name_or_list="about.html")


@app.route("/contact")
def contact():
    """
    Renders the "Contact" page.

    Returns:
        str: Rendered HTML template for the "Contact" page.
    """
    return render_template(template_name_or_list="contact.html")


@app.route("/post/<int:post_id>")
def show_post(post_id):
    """
    Renders a specific blog post based on its ID.

    Args:
        post_id (int): The ID of the blog post to display.

    Returns:
        str: Rendered HTML template for the specific blog post, or a 404 error when it does not exist.
    """
    requested_post = get_requested_post(post_id)
    return render_template(template_name_or_list="post.html", post=requested_post)


@app.route("/new-post", methods=["GET", "POST"])
def add_new_post():
    """
    Renders the form for a new blog post and saves the post when the form is valid.

    Returns:
        str | Response: Rendered HTML template for the form, or a redirect to the homepage after saving.
    """
    form = CreatePostForm()
    if form.validate_on_submit():
        new_post = BlogPost(
            title=form.title.data,
            subtitle=form.subtitle.data,
            author=form.author.data,
            img_url=form.img_url.data,
            body=form.body.data,
            date=date.today().strftime(DATE_FORMAT)
        )
        db.session.add(new_post)
        if is_post_saved(form):
            return redirect(url_for("get_all_posts"))
    return render_template(template_name_or_list="make-post.html", form=form, heading="New Post")


@app.route("/edit-post/<int:post_id>", methods=["GET", "POST"])
def edit_post(post_id):
    """
    Renders the form filled with an existing blog post and saves the changes. The original date is kept.

    Args:
        post_id (int): The ID of the blog post to edit.

    Returns:
        str | Response: Rendered HTML template for the form, or a redirect to the blog post after saving.
    """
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
    """
    Deletes a blog post. Only POST is accepted, so that a link cannot delete a post by accident.

    Args:
        post_id (int): The ID of the blog post to delete.

    Returns:
        Response: Redirect to the homepage.
    """
    post = get_requested_post(post_id)
    db.session.delete(post)
    db.session.commit()
    return redirect(url_for("get_all_posts"))


if __name__ == "__main__":
    app.run(port=5000)
