import os
import pytest
from app import create_app
from extensions import db
from app.auth.models import User
from werkzeug.security import generate_password_hash
import uuid

@pytest.fixture(scope="session")
def app():
    os.environ["APP_ENV"] = "testing"
    app = create_app()

    app.config.update({
        "TESTING": True,
        "WTF_CSRF_ENABLED": False
    })
    

    yield app


@pytest.fixture(scope="function")
def app_db(app):

    with app.app_context():
        print(f"\n[DB CHECK] Active DB: {app.config['SQLALCHEMY_DATABASE_URI']}")
        db.create_all()

        test_user = User(email="test_email@gmail.com", username="test_username", password_hash=generate_password_hash("test_password"), credit=100000)
        db.session.add(test_user)
        db.session.commit()

        yield db

        db.session.remove()
        db.drop_all()


@pytest.fixture(scope="function")
def client(app, app_db):

    return app.test_client()


@pytest.fixture(scope="function")
def runner(app):

    return app.test_cli_runner()


@pytest.fixture
def test_user():
    # Append a unique ID to the username to ensure it's always unique
    unique_suffix = str(uuid.uuid4())[:8]
    return User(
        email=f"test_{unique_suffix}@gmail.com",
        username=f"test_username_{unique_suffix}",
        password_hash="some_hash",
        credit=100000
    )