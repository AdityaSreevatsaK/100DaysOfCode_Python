import os
import secrets

from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, send_from_directory, url_for
from flask_login import LoginManager, current_user, login_required, login_user, logout_user
from flask_wtf.csrf import CSRFProtect
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from Database import db
from User import User

HASH_METHOD = "pbkdf2:sha256"
SALT_LENGTH = 8
FILES_FOLDER = "static/files"
CHEAT_SHEET = "cheat_sheet.pdf"

print("Day 68 - 100 Days of Code.")
print("Welcome to Authentication with Flask.")

load_dotenv()

# Only the CSS folder is public. Otherwise, /static/files/cheat_sheet.pdf would open without logging in.
app = Flask(__name__, static_folder="static/css", static_url_path="/static/css")
# Set FLASK_SECRET_KEY as an environment variable. The random fallback is for development and changes at every start.
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users.db"

CSRFProtect(app)
db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message = "Please log in to open that page."

with app.app_context():
    db.create_all()


@login_manager.user_loader
def load_user(user_id):
    """
    Loads the logged-in user from the ID stored in the session.

    Args:
        user_id (str): The ID of the user.

    Returns:
        User | None: The user, or None when the ID is not valid or the user no longer exists.
    """
    try:
        return db.session.get(User, int(user_id))
    except (ValueError, OverflowError):
        # The ID is not a number, or is too large for SQLite.
        return None


def get_redirect_target():
    """
    Finds the page to open after logging in. Addresses of other websites are ignored.

    Returns:
        str: The path the user had asked for, or the path of the secrets page.
    """
    target = request.args.get("next", "")
    # Browsers read // and /\ as the start of another website, and skip characters such as tabs.
    is_local_path = target.startswith("/") and not target.startswith("//") and "\\" not in target
    if is_local_path and target.isprintable():
        return target
    return url_for("show_secrets")


@app.route('/')
def home():
    """
    Renders the home page.

    Returns:
        str: Rendered HTML template for the home page.
    """
    return render_template(template_name_or_list="index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    """
    Renders the registration form, and creates the account and logs the user in when it is submitted.

    Returns:
        str | Response: Rendered HTML template for the form, or a redirect after the form is submitted.
    """
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not (name and email and password):
            flash("Please fill in every field.")
            return render_template(template_name_or_list="register.html"), 400

        new_user = User(
            name=name,
            email=email,
            password_hash=generate_password_hash(password, method=HASH_METHOD, salt_length=SALT_LENGTH)
        )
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
    """
    Renders the login form and logs the user in when the email and password are correct.

    Returns:
        str | Response: Rendered HTML template for the form, or a redirect after logging in.
    """
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        user = db.session.scalar(db.select(User).where(User.email == email))
        if user is None:
            flash("That email is not registered. Please try again or register.")
        elif not check_password_hash(user.password_hash, request.form.get("password", "")):
            flash("That password is incorrect. Please try again.")
        else:
            login_user(user)
            return redirect(get_redirect_target())
    return render_template(template_name_or_list="login.html")


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    """
    Logs the user out. Only POST is accepted, so that a link on another website cannot do it.

    Returns:
        Response: Redirect to the home page.
    """
    logout_user()
    return redirect(url_for("home"))


@app.route("/secrets")
@login_required
def show_secrets():
    """
    Renders the secrets page for logged-in users.

    Returns:
        str: Rendered HTML template for the secrets page with the name of the user.
    """
    return render_template(template_name_or_list="secrets.html", name=current_user.name)


@app.route("/download")
@login_required
def download():
    """
    Sends the cheat sheet to logged-in users.

    Returns:
        Response: The PDF file as a download.
    """
    return send_from_directory(directory=FILES_FOLDER, path=CHEAT_SHEET, as_attachment=True)


if __name__ == "__main__":
    app.run(port=5000)
