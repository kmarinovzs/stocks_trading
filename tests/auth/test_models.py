import pytest
from sqlalchemy.exc import IntegrityError
from app.auth.models import User

def test_email_unique(app_db):
    user1 = User(email="duplicate@email.com", username="user1", password_hash="hashed_password", credit=50000)
    app_db.session.add(user1)
    app_db.session.commit()

    user2 = User(email="duplicate@email.com", username="user2", password_hash="hashed_password", credit=10000)

    app_db.session.add(user2)

    with pytest.raises(IntegrityError):
        app_db.session.commit()


def test_username_unique(app_db):
    user1 = User(email="example1@email.com", username="user1", password_hash="hashed_password", credit=50000)
    app_db.session.add(user1)
    app_db.session.commit()

    user2 = User(email="example2@email.com", username="user1", password_hash="hashed_password", credit=10000)

    app_db.session.add(user2)

    with pytest.raises(IntegrityError):
        app_db.session.commit()


def test_hash_nullable(app_db):
    user = User(email="demo@example.com", username="user1", password_hash=None, credit=10000)

    app_db.session.add(user)

    with pytest.raises(IntegrityError):
        app_db.session.commit()