import pytest
from werkzeug.security import generate_password_hash

from app.auth.models import User
from extensions import db


@pytest.fixture
def authenticated_user(app_db):
    user = User(
        email="flow_user@example.com",
        username="flow_user",
        password_hash=generate_password_hash("valid-password"),
        credit=50000,
    )
    db.session.add(user)
    db.session.commit()
    return user
