from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from Database import db


class BlogPost(db.Model):
    """
    Database model for a single blog post, which has one author and many comments.
    """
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
