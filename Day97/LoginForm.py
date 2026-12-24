from flask_wtf import FlaskForm
from wtforms import EmailField, PasswordField, SubmitField
from wtforms.validators import DataRequired


class LoginForm(FlaskForm):
    """
    Form used to log in.
    """
    email = EmailField(label="Email", validators=[DataRequired()], render_kw={"autocomplete": "email"})
    password = PasswordField(
        label="Password",
        validators=[DataRequired()],
        render_kw={"autocomplete": "current-password"}
    )
    submit = SubmitField(label="Log In")
