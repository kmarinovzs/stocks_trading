from flask_sqlalchemy import SQLAlchemy
from extensions import db

class Base(db.Model):
    __abstract__ = True

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
