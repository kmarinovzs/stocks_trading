import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY')

    SQLALCHEMY_DATABASE_URI = "sqlite:///data.db"

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    TESTING = False
    DEBUG = True

class DevelopmentConfig(Config):
    SQLALCHEMY_DATABASE_URI = "sqlite:///dev.db"

class TestingConfig(Config):
    SQLALCHEMY_DATABASE_URI = "sqlite:///test.db"
    TESTING = True
    DEBUG = False

class ProductionConfig(Config):
    DEBUG = False
    TESTING = False