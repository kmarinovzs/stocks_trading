from flask_sqlalchemy import SQLAlchemy
from flask_mailman import Mail
from flask_login import LoginManager
import yfinance as yf


db = SQLAlchemy()
mail = Mail()
login_manager = LoginManager()
login_manager.login_view = "main.login"