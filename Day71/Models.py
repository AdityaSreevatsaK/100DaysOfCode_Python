import hashlib

from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base class for the database models."""


db = SQLAlchemy(model_class=Base)


class User(UserMixin, db.Model):
    """Database model for a registered user, who can write many posts and comments."""
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(250), unique=True)
    password_hash: Mapped[str] = mapped_column(String(250))
    name: Mapped[str] = mapped_column(String(100))
    posts = relationship("BlogPost", back_populates="author")
    comments = relationship("Comment", back_populates="author")

    @property
    def is_admin(self):
        """Method to check whether the user is the admin, who is the first person to register."""
        return self.id == 1

    @property
    def avatar_url(self):
        """Method to build the address of the user's Gravatar image from the SHA-256 hash of the email."""
        email_hash = hashlib.sha256(self.email.strip().lower().encode("utf-8")).hexdigest()
        return f"https://www.gravatar.com/avatar/{email_hash}?s=100&d=retro&r=g"


class BlogPost(db.Model):
    """Database model for a single blog post, which has one author and many comments."""
    __tablename__ = "blog_posts"

    id: Mapped[int] = mapped_column(primary_key=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    title: Mapped[str] = mapped_column(String(250), unique=True)
    subtitle: Mapped[str] = mapped_column(String(250))
    date: Mapped[str] = mapped_column(String(50))
    body: Mapped[str] = mapped_column(Text)
    img_url: Mapped[str] = mapped_column(String(500))
    author = relationship("User", back_populates="posts")
    # Deleting a post also deletes its comments.
    comments = relationship("Comment", back_populates="parent_post", cascade="all, delete-orphan")


class Comment(db.Model):
    """Database model for a comment, which has one author and belongs to one blog post."""
    __tablename__ = "comments"

    id: Mapped[int] = mapped_column(primary_key=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    post_id: Mapped[int] = mapped_column(ForeignKey("blog_posts.id"))
    text: Mapped[str] = mapped_column(Text)
    author = relationship("User", back_populates="comments")
    parent_post = relationship("BlogPost", back_populates="comments")
