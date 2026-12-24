from conftest import client

def test_login_success(client):
    email = "deewakar@2008.com"
    client.post(
        '/users/',
        json = {
            "name": "Deewakar",
            "email": email,
            "password": "string"
        }
    )

    response = client.post(
        '/auth/login',
        json = {
            "email": email,
            "password": "string"
        }
    )
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"].lower() == "bearer"

def test_login_wrong_password(client):
    email = "deewakar@2008.com"
    client.post(
        '/users/',
        json = {
            "name": "Deewakar",
            "email": email,
            "password": "string"
        }
    )

    response = client.post(
        '/auth/login',
        json = {
            "email": email,
            "password": "nigga"
        }
    )
    assert response.status_code == 401

def test_login_nonexistentuser(client):
    email = "deewakar@2008.com"
    client.post(
        '/users/',
        json = {
            "name": "Deewakar",
            "email": email,
            "password": "string"
        }
    )

    response = client.post(
        '/auth/login',
        json = {
            "email": "nigga@124.com",
            "password": "string"
        }
    )

    assert response.status_code == 401

def test_me_without_token(client):
    response = client.get("/auth/me")
    assert response.status_code == 401

def test_me_with_invalid_token(client):
    response = client.get(
        "/auth/me",
        headers=  {
            "Authorization" : "Bearer invalid.jwt.token"
        }
    )
    response.status_code == 401

def test_logout(client):
    email = "deewakar@2008.com"
    client.post(
        '/users/',
        json = {
            "name": "Deewakar",
            "email": email,
            "password": "string"
        }
    )

    login = client.post(
        '/auth/login',
        json = {
            "email": email,
            "password": "string"
        }
    )

    token = login.json()["access_token"]
    response = client.post(
        "/auth/logout",
        headers={
            "Authorization" : f"Bearer {token}"
        }
    )
    assert response.status_code in (200,204)

def test_revoked_token_cannot_access_me(client):

    email = "deewakar@2008.com"
    client.post(
        '/users/',
        json = {
            "name": "Deewakar",
            "email": email,
            "password": "string"
        }
    )

    login = client.post(
        '/auth/login',
        json = {
            "email": email,
            "password": "string"
        }
    )
    token = login.json()["access_token"]

    login_check = client.get(
        "/auth/me",
        headers=  {
            "Authorization" : f"Bearer {token}"
        }
    )
    assert login_check.status_code == 200

    logout = client.post(
        "/auth/logout",
        headers={
            "Authorization" : f"Bearer {token}"
        }
    )

    assert logout.status_code in (200,204)

    response = client.get(
        "/auth/me",
        headers=  {
            "Authorization" : f"Bearer {token}"
        }
    )

    assert response.status_code == 401