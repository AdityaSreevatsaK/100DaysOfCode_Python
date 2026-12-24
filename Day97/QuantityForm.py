from flask_wtf import FlaskForm
from wtforms import IntegerField
from wtforms.validators import InputRequired, NumberRange

from Product import MAX_QUANTITY_PER_PRODUCT


class QuantityForm(FlaskForm):
    """
    Form used to choose how many of a product to buy.
    """
    quantity = IntegerField(
        label="Quantity",
        validators=[InputRequired(), NumberRange(min=1, max=MAX_QUANTITY_PER_PRODUCT)]
    )
