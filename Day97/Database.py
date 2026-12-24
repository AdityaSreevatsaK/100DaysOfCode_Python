from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """
    Base class shared by every database model.
    """


db = SQLAlchemy(model_class=Base)
