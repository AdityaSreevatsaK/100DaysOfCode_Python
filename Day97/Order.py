from datetime import datetime, timezone

from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from Database import db


class Order(db.Model):
    """
    Database model for a paid order. The checkout token is unique, so sending a form twice cannot create two orders.
    """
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
