from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from Database import db


class CartItem(db.Model):
    """
    Database model for one product in the cart of a user. No price is stored, so the cart always shows the current one.
    """
    __tablename__ = "cart_items"
    __table_args__ = (UniqueConstraint("user_id", "product_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    quantity: Mapped[int]
    product = relationship("Product", lazy="joined")

    @property
    def subtotal_paise(self):
        """
        Method to work out the price of this line of the cart.
        """
        return self.product.price_paise * self.quantity

    @property
    def is_available(self):
        """
        Method to check whether there is still enough stock for this line of the cart.
        """
        return self.quantity <= self.product.max_quantity
