from datetime import datetime, timezone

from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import CheckConstraint, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base class shared by every database model."""


db = SQLAlchemy(model_class=Base)


class User(UserMixin, db.Model):
    """Database model for a registered customer."""
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(250), unique=True)
    password_hash: Mapped[str] = mapped_column(String(250))
    name: Mapped[str] = mapped_column(String(100))


class Product(db.Model):
    """Database model for a product. The price is stored in whole paise, so that totals are always exact."""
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
        """Method to find how many can be bought in one order: at most 10, and never more than the stock."""
        return min(self.stock, 10)


class CartItem(db.Model):
    """Database model for one product in the cart of a user. The price is always the current one of the product."""
    __tablename__ = "cart_items"
    __table_args__ = (UniqueConstraint("user_id", "product_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    quantity: Mapped[int]
    product = relationship("Product", lazy="joined")

    @property
    def subtotal_paise(self):
        """Method to work out the price of this line of the cart."""
        return self.product.price_paise * self.quantity

    @property
    def is_available(self):
        """Method to check whether there is still enough stock for this line of the cart."""
        return self.quantity <= self.product.max_quantity


class Order(db.Model):
    """Database model for a paid order. The checkout token is unique, so one checkout cannot create two orders."""
    __tablename__ = "orders"
    __table_args__ = (UniqueConstraint("user_id", "checkout_token"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    checkout_token: Mapped[str] = mapped_column(String(32))
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))
    full_name: Mapped[str] = mapped_column(String(100))
    address: Mapped[str] = mapped_column(String(250))
    city: Mapped[str] = mapped_column(String(100))
    pin_code: Mapped[str] = mapped_column(String(6))
    total_paise: Mapped[int]
    payment_reference: Mapped[str] = mapped_column(String(100))
    items = relationship("OrderItem")


class OrderItem(db.Model):
    """Database model for one line of an order. The name and price are copied, so later changes do not alter it."""
    __tablename__ = "order_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"))
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    product_name: Mapped[str] = mapped_column(String(100))
    unit_price_paise: Mapped[int]
    quantity: Mapped[int]

    @property
    def subtotal_paise(self):
        """Method to work out the price of this line of the order."""
        return self.unit_price_paise * self.quantity
