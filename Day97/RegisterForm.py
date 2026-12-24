from flask_wtf import FlaskForm
from wtforms import EmailField, PasswordField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, Length


class RegisterForm(FlaskForm):
    """
    Form used to register a new customer.
    """
    name = StringField(label="Name", validators=[DataRequired(), Length(max=100)], render_kw={"autocomplete": "name"})
    email = EmailField(
        label="Email",
        validators=[DataRequired(), Email(), Length(max=250)],
        render_kw={"autocomplete": "email"}
    )
    password = PasswordField(
        label="Password (at least 8 characters)",
        validators=[DataRequired(), Length(min=8, max=128)],
        render_kw={"autocomplete": "new-password"}
    )
    submit = SubmitField(label="Create Account")
