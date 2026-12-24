from flask_wtf import FlaskForm
from wtforms import BooleanField, IntegerField, StringField, SubmitField
from wtforms.validators import URL, DataRequired, Length, NumberRange, Optional, Regexp


def strip_text(value):
    """
    Removes the spaces around the text entered in a field.

    Args:
        value (str | None): The text entered.

    Returns:
        str | None: The text without the spaces around it.
    """
    return value.strip() if value else value


def web_address_validators():
    """
    Creates the validators for a field which holds a web address.

    Returns:
        list: Validators which accept only http and https URLs.
    """
    # The URL validator accepts any scheme, and a "javascript:" link would run as code when clicked.
    return [DataRequired(), Length(max=500), URL(),
            Regexp(regex=r"https?://", message="Enter a URL starting with http:// or https://.")]


class CafeForm(FlaskForm):
    """
    Form to add a new cafe.
    """
    name = StringField(label="Cafe name", filters=[strip_text], validators=[DataRequired(), Length(max=100)])
    location = StringField(label="Location", filters=[strip_text], validators=[DataRequired(), Length(max=100)])
    map_url = StringField(label="Google Maps URL", filters=[strip_text], validators=web_address_validators())
    img_url = StringField(label="Image URL", filters=[strip_text], validators=web_address_validators())
    seats = StringField(label="Seats, for example 20-30", filters=[strip_text],
                        validators=[DataRequired(), Length(max=50)])
    coffee_price = IntegerField(label="Coffee price in rupees (optional)",
                                validators=[Optional(), NumberRange(min=0, max=99999)])
    has_wifi = BooleanField(label="Has Wi-Fi")
    has_sockets = BooleanField(label="Has power sockets")
    has_toilet = BooleanField(label="Has a toilet")
    can_take_calls = BooleanField(label="Calls can be taken")
    submit = SubmitField(label="Add cafe")
