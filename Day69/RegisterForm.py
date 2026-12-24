from flask_wtf import FlaskForm
from wtforms import EmailField, PasswordField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, Length


class RegisterForm(FlaskForm):
    """
    Form used to register a new user.
    """
    name = StringField(label="Name", validators=[DataRequired(), Length(max=100)])
    email = EmailField(label="Email", validators=[DataRequired(), Email(), Length(max=250)])
    password = PasswordField(label="Password", validators=[DataRequired(), Length(min=8)])
    submit = SubmitField(label="Sign Me Up")
