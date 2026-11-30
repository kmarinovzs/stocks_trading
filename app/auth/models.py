from flask_login import UserMixin
from sqlalchemy import CheckConstraint
from extensions import db, login_manager
from app.basemodel.basemodel import Base
from uuid_extensions import uuid7


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(Base, UserMixin):
    __tablename__ = "users"

    id = db.Column((db.Integer), primary_key=True, nullable=False)
    #uuid = db.Column(db.String(36), unique=True, nullable=False, default=lambda: str(uuid7()))
    email = db.Column(db.String(120), unique=True, nullable=False)
    username = db.Column(db.String(30), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    credit = db.Column(db.Numeric(precision=10, scale=2), nullable=False)

    transactions = db.relationship("Transaction", backref="user", lazy=True)