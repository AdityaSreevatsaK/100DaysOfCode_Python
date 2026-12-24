from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from Database import db


class BlogPost(db.Model):
    """
    Database model for a single blog post.
    """
    __tablename__ = "blog_posts"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(250), unique=True)
    subtitle: Mapped[str] = mapped_column(String(250))
    date: Mapped[str] = mapped_column(String(50))
    body: Mapped[str] = mapped_column(Text)
    author: Mapped[str] = mapped_column(String(100))
    img_url: Mapped[str] = mapped_column(String(500))
