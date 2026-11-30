def test_register_form(client):
    response = client.post("/register", data={
        
        "level": "advanced",
        "email": "test_email_new@gmail.com",
        "username": "test_username_new",
        "password": "test_password_new",
        "confirmation": "test_password_new"
    }, follow_redirects=True)

    assert response.status_code == 200


def test_login_form(client, app_db):
    response = client.post("/login", data={
        "username": "test_username",
        "password": "test_password",
        "remember_me": True
    }, follow_redirects=True)

    cookie = client.get_cookie("remember_token")

    assert response.status_code == 200
    assert cookie is not None