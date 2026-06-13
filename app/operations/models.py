from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from extensions import db
from app.base.base import Base

class Transaction(Base):
    __tablename__ = "transactions"

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    symbol = db.Column(db.String, nullable=False)
    date = db.Column(db.DateTime)
    type = db.Column(db.String(5), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    count = db.Column(db.Integer, nullable=False)

class Stock(Base):
    __tablename__ = "stocks"

    symbol = db.Column(db.String(10), unique=True)
    name = db.Column(db.String(100))
    status = db.Column(db.String(10))