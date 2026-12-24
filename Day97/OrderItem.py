from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from Database import db


class OrderItem(db.Model):
    """
    Database model for one line of an order. The name and price are copied, so later changes do not alter old orders.
    """
    __tablename__ = "order_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"))
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    product_name: Mapped[str] = mapped_column(String(100))
    unit_price_paise: Mapped[int]
    quantity: Mapped[int]

    @property
    def subtotal_paise(self):
        """
        Method to work out the price of this line of the order.
        """
        return self.unit_price_paise * self.quantity
