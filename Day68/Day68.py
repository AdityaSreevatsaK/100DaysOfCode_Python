import os
import secrets

from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, send_from_directory, url_for
from flask_login import LoginManager, UserMixin, current_user, login_required, login_user, logout_user
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect
from sqlalchemy import String
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from werkzeug.security import check_password_hash, generate_password_hash

print("Day 68 - 100 Days of Code.")
print("Welcome to Authentication with Flask.")

load_dotenv()


class Base(DeclarativeBase):
    """Base class for the database model."""


# Only the CSS folder is public. Otherwise, /static/files/cheat_sheet.pdf would open without logging in.
app = Flask(__name__, static_folder="static/css", static_url_path="/static/css")
# Set FLASK_SECRET_KEY as an environment variable. The random fallback is for development and changes at every start.
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users.db"

CSRFProtect(app)
db = SQLAlchemy(app=app, model_class=Base)

login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message = "Please log in to open that page."


class User(UserMixin, db.Model):
    """Database model for a registered user."""
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(250), unique=True)
    password_hash: Mapped[str] = mapped_column(String(250))
    name: Mapped[str] = mapped_column(String(100))


with app.app_context():
    db.create_all()


@login_manager.user_loader
def load_user(user_id):
    """Loads the logged-in user from the ID stored in the session."""
    return db.session.get(User, int(user_id))


@app.route('/')
def home():
    """Renders the home page."""
    return render_template(template_name_or_list="index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    """Renders the registration form, and creates the account and logs the user in when it is submitted."""
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not (name and email and password):
            flash("Please fill in every field.")
            return render_template(template_name_or_list="register.html"), 400

        password_hash = generate_password_hash(password, method="pbkdf2:sha256", salt_length=8)
        new_user = User(name=name, email=email, password_hash=password_hash)
        db.session.add(new_user)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash("That email is already registered. Please log in instead.")
            return redirect(url_for("login"))
        login_user(new_user)
        return redirect(url_for("show_secrets"))
    return render_template(template_name_or_list="register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    """Renders the login form and logs the user in when the email and password are correct."""
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        user = db.session.scalar(db.select(User).where(User.email == email))
        if user is None:
            flash("That email is not registered. Please try again or register.")
        elif not check_password_hash(user.password_hash, request.form.get("password", "")):
            flash("That password is incorrect. Please try again.")
        else:
            login_user(user)
            # The address in "next" is only compared, never opened, so it cannot lead to another website.
            if request.args.get("next") == url_for("download"):
                return redirect(url_for("download"))
            return redirect(url_for("show_secrets"))
    return render_template(template_name_or_list="login.html")


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    """Logs the user out. Only POST is accepted, so that a link on another website cannot do it."""
    logout_user()
    return redirect(url_for("home"))


@app.route("/secrets")
@login_required
def show_secrets():
    """Renders the secrets page for logged-in users."""
    return render_template(template_name_or_list="secrets.html", name=current_user.name)


@app.route("/download")
@login_required
def download():
    """Sends the cheat sheet to logged-in users."""
    return send_from_directory(directory="static/files", path="cheat_sheet.pdf", as_attachment=True)


if __name__ == "__main__":
    app.run(port=5000)
