from extensions import db
from app.basemodel.basemodel import Base
from sqlalchemy import CheckConstraint
from sqlalchemy.dialects.postgresql import UUID

class Transaction(Base):
    __tablename__ = "transactions"

    user_id = db.Column((db.Integer), db.ForeignKey("users.id"), nullable=False)
    symbol = db.Column(db.String, nullable=False)
    date = db.Column(db.DateTime, nullable=False)
    transaction_type = db.Column(db.String(5), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    count = db.Column(db.Integer, nullable=False)


class Stock(Base):
    __tablename__ = "stocks"

    symbol = db.Column(db.String(10), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(10), nullable=False)