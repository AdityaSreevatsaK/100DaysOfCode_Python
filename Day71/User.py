import hashlib

from flask_login import UserMixin
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from Database import db

ADMIN_USER_ID = 1
GRAVATAR_URL = "https://www.gravatar.com/avatar"


class User(UserMixin, db.Model):
    """
    Database model for a registered user, who can write many posts and comments.
    """
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(250), unique=True)
    password_hash: Mapped[str] = mapped_column(String(250))
    name: Mapped[str] = mapped_column(String(100))
    posts = relationship("BlogPost", back_populates="author")
    comments = relationship("Comment", back_populates="author")

    @property
    def is_admin(self):
        """
        Method to check whether the user is the admin, who is the first person to register.
        """
        return self.id == ADMIN_USER_ID

    @property
    def avatar_url(self):
        """
        Method to build the address of the user's Gravatar image from the SHA-256 hash of the email.
        """
        email_hash = hashlib.sha256(self.email.strip().lower().encode("utf-8")).hexdigest()
        return f"{GRAVATAR_URL}/{email_hash}?s=100&d=retro&r=g"
