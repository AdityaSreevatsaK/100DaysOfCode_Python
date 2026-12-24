from sqlalchemy import CheckConstraint, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from Database import db

MAX_QUANTITY_PER_PRODUCT = 10


class Product(db.Model):
    """
    Database model for a product. The price is stored in whole paise, so that totals are always exact.
    """
    __tablename__ = "products"
    __table_args__ = (CheckConstraint("stock >= 0"), CheckConstraint("price_paise > 0"))

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    category: Mapped[str] = mapped_column(String(50))
    description: Mapped[str] = mapped_column(Text)
    image: Mapped[str] = mapped_column(String(100))
    price_paise: Mapped[int]
    stock: Mapped[int]

    @property
    def max_quantity(self):
        """
        Method to find how many of the product can be bought in one order at the moment.
        """
        return min(self.stock, MAX_QUANTITY_PER_PRODUCT)
