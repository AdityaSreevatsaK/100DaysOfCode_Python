import secrets

from flask_wtf import FlaskForm
from wtforms import EmailField, HiddenField, IntegerField, PasswordField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, InputRequired, Length, NumberRange, Regexp


class RegisterForm(FlaskForm):
    """Form used to register a new customer."""
    name = StringField(label="Name", validators=[DataRequired(), Length(max=100)], render_kw={"autocomplete": "name"})
    email = EmailField(label="Email", validators=[DataRequired(), Email(), Length(max=250)],
                       render_kw={"autocomplete": "email"})
    password = PasswordField(label="Password (at least 8 characters)",
                             validators=[DataRequired(), Length(min=8, max=128)],
                             render_kw={"autocomplete": "new-password"})
    submit = SubmitField(label="Create Account")


class LoginForm(FlaskForm):
    """Form used to log in."""
    email = EmailField(label="Email", validators=[DataRequired()], render_kw={"autocomplete": "email"})
    password = PasswordField(label="Password", validators=[DataRequired()],
                             render_kw={"autocomplete": "current-password"})
    submit = SubmitField(label="Log In")


class QuantityForm(FlaskForm):
    """Form used to choose how many of a product to buy."""
    quantity = IntegerField(label="Quantity", validators=[InputRequired(), NumberRange(min=1)])


class CheckoutForm(FlaskForm):
    """Form used to place an order. It asks for delivery details only, never for card details."""
    full_name = StringField(label="Full name", validators=[DataRequired(), Length(max=100)],
                            render_kw={"autocomplete": "name"})
    address = StringField(label="Address", validators=[DataRequired(), Length(max=250)],
                          render_kw={"autocomplete": "street-address"})
    city = StringField(label="City", validators=[DataRequired(), Length(max=100)],
                       render_kw={"autocomplete": "address-level2"})
    pin_code = StringField(label="PIN code",
                           validators=[DataRequired(),
                                       Regexp(regex=r"[1-9][0-9]{5}\Z", message="Enter a PIN code of 6 digits.")],
                           render_kw={"autocomplete": "postal-code", "inputmode": "numeric"})
    # A new token for every opening of the page, so that sending the same page twice places only one order.
    checkout_token = HiddenField(default=lambda: secrets.token_hex(16),
                                 validators=[Regexp(regex=r"[0-9a-f]{32}\Z",
                                                    message="This page is not valid. Please open the checkout again.")])
    # The total the customer saw. It is only compared with the real total, and is never used as the amount to pay.
    shown_total = HiddenField()
    pay = SubmitField(label="Simulate a Successful Payment")
    decline = SubmitField(label="Simulate a Declined Payment")
