from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from extensions import db, login_manager
from app.base.base import Base


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(Base, UserMixin):
    __tablename__ = "users"

    email = db.Column(db.String(120), unique=True, nullable=False)
    username = db.Column(db.String(30), unique=True, nullable=False)
    hash = db.Column(db.String(256), nullable=False)
    credit = db.Column(db.Float)

    transactions = db.relationship("Transaction", backref="user", lazy=True)