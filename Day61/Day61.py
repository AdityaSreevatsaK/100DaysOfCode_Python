import os
import secrets

from flask import Flask, render_template
from flask_bootstrap import Bootstrap5
from flask_wtf import FlaskForm
from wtforms import EmailField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email, Length

# Demo login published in the course. Never keep real credentials in the code.
DEMO_EMAIL = "admin@email.com"
DEMO_PASSWORD = "12345678"
MINIMUM_PASSWORD_LENGTH = 8

app = Flask(__name__)
# The secret key signs the CSRF token. A random key is used when none is set in the environment.
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex()
bootstrap = Bootstrap5(app)

print("Day 61 - 100 Days of Code.")
print("Welcome to Flask Secrets.")


class LoginForm(FlaskForm):
    """
    Form to log in with an email address and a password.
    """
    email = EmailField(label="Email", validators=[DataRequired(), Email()])
    password = PasswordField(label="Password", validators=[DataRequired(), Length(min=MINIMUM_PASSWORD_LENGTH)])
    submit = SubmitField(label="Log In")


@app.route("/")
def home():
    """
    Renders the home page.

    Returns:
        str: Rendered HTML template for the home page.
    """
    return render_template(template_name_or_list="index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    """
    Renders the login page and checks the submitted credentials.

    Returns:
        str: Rendered HTML template for the login page, or for the success or denied page after a valid submission.
    """
    login_form = LoginForm()
    if login_form.validate_on_submit():
        if login_form.email.data == DEMO_EMAIL and login_form.password.data == DEMO_PASSWORD:
            return render_template(template_name_or_list="success.html")
        return render_template(template_name_or_list="denied.html")
    return render_template(template_name_or_list="login.html", form=login_form)


if __name__ == "__main__":
    app.run(port=5000)
