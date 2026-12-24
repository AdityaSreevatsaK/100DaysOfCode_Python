import secrets

from flask_wtf import FlaskForm
from wtforms import HiddenField, StringField, SubmitField
from wtforms.validators import DataRequired, Length, Regexp

TOKEN_BYTES = 16


def create_checkout_token():
    """
    Creates the token that identifies one opening of the checkout page.

    Returns:
        str: A random token of 32 hexadecimal characters.
    """
    return secrets.token_hex(TOKEN_BYTES)


class CheckoutForm(FlaskForm):
    """
    Form used to place an order. It asks for delivery details only, never for card details.
    """
    full_name = StringField(
        label="Full name",
        validators=[DataRequired(), Length(max=100)],
        render_kw={"autocomplete": "name"}
    )
    address = StringField(
        label="Address",
        validators=[DataRequired(), Length(max=250)],
        render_kw={"autocomplete": "street-address"}
    )
    city = StringField(
        label="City",
        validators=[DataRequired(), Length(max=100)],
        render_kw={"autocomplete": "address-level2"}
    )
    pin_code = StringField(
        label="PIN code",
        validators=[DataRequired(), Regexp(regex=r"[1-9][0-9]{5}\Z", message="Enter a PIN code of 6 digits.")],
        render_kw={"autocomplete": "postal-code", "inputmode": "numeric"}
    )
    checkout_token = HiddenField(
        default=create_checkout_token,
        validators=[Regexp(regex=r"[0-9a-f]{32}\Z", message="This page is not valid. Please open the checkout again.")]
    )
    # The total the customer saw. It is only compared with the real total, and is never used as the amount to pay.
    shown_total = HiddenField()
    pay = SubmitField(label="Simulate a Successful Payment")
    decline = SubmitField(label="Simulate a Declined Payment")
