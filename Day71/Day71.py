from datetime import date
from functools import wraps

from dotenv import load_dotenv
from flask import Flask, abort, flash, redirect, render_template, request, url_for
from flask_bootstrap import Bootstrap5
from flask_ckeditor import CKEditor
from flask_login import LoginManager, current_user, login_required, login_user, logout_user
from flask_wtf import CSRFProtect
from sqlalchemy.exc import IntegrityError
from werkzeug.middleware.proxy_fix import ProxyFix
from werkzeug.security import check_password_hash, generate_password_hash

from Forms import CommentForm, CreatePostForm, LoginForm, RegisterForm
from Models import BlogPost, Comment, User, db
from deployment_config import get_database_url, get_secret_key, is_production
from sample_posts import sample_posts

print("Day 71 - 100 Days of Code.")
print("Welcome to Deploying the Blog Website.")

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = get_secret_key()
app.config["SQLALCHEMY_DATABASE_URI"] = get_database_url()
# Hosted databases close idle connections, so each connection is tested before it is used.
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_pre_ping": True}
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["CKEDITOR_SERVE_LOCAL"] = True

if is_production():
    # Browsers send this cookie over HTTPS only.
    app.config["SESSION_COOKIE_SECURE"] = True
    # The host's proxy receives the HTTPS request and passes it on as HTTP. This reads the original scheme from the
    # last proxy only, because a visitor could forge the earlier values.
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1)

Bootstrap5(app)
CKEditor(app)
CSRFProtect(app)
db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message = "Please log in to continue."

with app.app_context():
    db.create_all()


@login_manager.user_loader
def load_user(user_id):
    """Loads the logged-in user from the ID stored in the session."""
    return db.session.get(User, int(user_id))


def admin_only(function):
    """Decorator that allows only the admin to open a page. Everyone else receives a 403 error."""

    @wraps(function)
    def wrapper(*args, **kwargs):
        if not (current_user.is_authenticated and current_user.is_admin):
            abort(403)
        return function(*args, **kwargs)

    return wrapper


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


@app.route("/health")
def health():
    """Tells the host that the blog is running. It leaves the database alone, so that a free one can sleep."""
    return {"status": "ok"}


@app.route("/register", methods=["GET", "POST"])
def register():
    """Renders the registration form, and creates the account and logs the user in when the form is valid."""
    form = RegisterForm()
    if form.validate_on_submit():
        password_hash = generate_password_hash(form.password.data, method="pbkdf2:sha256", salt_length=8)
        new_user = User(name=form.name.data, email=form.email.data.lower(), password_hash=password_hash)
        db.session.add(new_user)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash("That email is already registered. Please log in instead.")
            return redirect(url_for("login"))
        # The first person to register is the admin, and the blog starts with their sample posts.
        if new_user.is_admin:
            for sample_post in sample_posts:
                db.session.add(BlogPost(author=new_user, **sample_post))
            db.session.commit()
        login_user(new_user)
        return redirect(url_for("get_all_posts"))
    return render_template(template_name_or_list="register.html", form=form)


@app.route("/login", methods=["GET", "POST"])
def login():
    """Renders the login form and logs the user in when the email and password are correct."""
    form = LoginForm()
    if form.validate_on_submit():
        user = db.session.scalar(db.select(User).where(User.email == form.email.data.lower()))
        if user is None:
            flash("That email is not registered. Please try again or register.")
        elif not check_password_hash(user.password_hash, form.password.data):
            flash("That password is incorrect. Please try again.")
        else:
            login_user(user)
            # Only the ID of a post is accepted, never an address, so it cannot lead to another website.
            post_id = request.args.get("post_id", type=int)
            if post_id is None:
                return redirect(url_for("get_all_posts"))
            return redirect(url_for("show_post", post_id=post_id))
    return render_template(template_name_or_list="login.html", form=form)


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    """Logs the user out. Only POST is accepted, so that a link on another website cannot do it."""
    logout_user()
    return redirect(url_for("get_all_posts"))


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


@app.route("/post/<int:post_id>", methods=["GET", "POST"])
def show_post(post_id):
    """Renders a specific blog post with its comments, and saves a new comment from a logged-in user."""
    requested_post = get_requested_post(post_id)
    if request.method == "POST" and not current_user.is_authenticated:
        flash(login_manager.login_message)
        return redirect(url_for("login", post_id=post_id))

    form = CommentForm()
    if form.validate_on_submit():
        new_comment = Comment(text=form.comment_text.data, author=current_user, parent_post=requested_post)
        db.session.add(new_comment)
        db.session.commit()
        # Redirecting stops a page refresh from posting the comment again.
        return redirect(url_for("show_post", post_id=post_id))
    return render_template(template_name_or_list="post.html", post=requested_post, form=form)


@app.route("/new-post", methods=["GET", "POST"])
@admin_only
def add_new_post():
    """Renders the form for a new blog post and saves the post when the form is valid."""
    form = CreatePostForm()
    if form.validate_on_submit():
        new_post = BlogPost(
            title=form.title.data,
            subtitle=form.subtitle.data,
            img_url=form.img_url.data,
            body=form.body.data,
            author_id=current_user.id,
            date=date.today().strftime("%B %d, %Y")
        )
        db.session.add(new_post)
        if is_post_saved(form):
            return redirect(url_for("get_all_posts"))
    return render_template(template_name_or_list="make-post.html", form=form, heading="New Post")


@app.route("/edit-post/<int:post_id>", methods=["GET", "POST"])
@admin_only
def edit_post(post_id):
    """Renders the form filled with an existing blog post and saves the changes. The original date is kept."""
    post = get_requested_post(post_id)
    form = CreatePostForm(obj=post)
    if form.validate_on_submit():
        post.title = form.title.data
        post.subtitle = form.subtitle.data
        post.img_url = form.img_url.data
        post.body = form.body.data
        if is_post_saved(form):
            return redirect(url_for("show_post", post_id=post_id))
    return render_template(template_name_or_list="make-post.html", form=form, heading="Edit Post")


@app.route("/delete/<int:post_id>", methods=["POST"])
@admin_only
def delete_post(post_id):
    """Deletes a blog post along with its comments. Only POST is accepted, so that a link cannot delete a post."""
    post = get_requested_post(post_id)
    db.session.delete(post)
    db.session.commit()
    return redirect(url_for("get_all_posts"))


if __name__ == "__main__":
    app.run(port=5000)
