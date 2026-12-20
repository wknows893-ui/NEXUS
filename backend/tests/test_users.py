from conftest import client

def create_test_user(client,email = "deewakar@2008.com"):

    response = client.post(
        '/users/',
        json = {
            "name": "Deewakar",
            "email": email,
            "password": "string"
        }
    )
    return response

# Test user creation 
def test_create_new_user(client):
    response = create_test_user(client)

    assert response.status_code == 200
    data = response.json()

    assert data["name"] == "Deewakar"
    assert data["email"] == "deewakar@2008.com"
    assert data["status"] == "ACTIVE"

    assert "password_hash" not in data
    assert "password" not in data

# Test duplicate user with duplicate email
def test_create_duplicate_user(client):
    create_test_user(client)
    response = create_test_user(client)

    assert response.status_code == 400
    assert response.json()['detail'] == (
        "User with such email already exists !"
    )

# Test retrieving a user
def test_get_user(client):
    user_resp = create_test_user(client)
    response = client.get(
        f'/users/{user_resp.json()["id"]}'
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Deewakar"
    assert response.json()["email"] == "deewakar@2008.com"

# Test non-existent user
def test_get_non_existent_user(client):
    response = client.get(
        f'/users/1020304940'
    )
    assert response.status_code == 404

# Test updating user
def test_update_a_user(client):
    user_resp = create_test_user(client)
    response = client.patch(
        f'/users/{user_resp.json()["id"]}',
        json = {
            "name": "string"
        }
    )
    assert response.status_code == 200
    assert response.json()["name"] == "string"
    assert response.json()["email"] == "deewakar@2008.com"

# Test deactivating a user
def test_deactivate_user(client) :
    user_resp = create_test_user(client)
    response = client.delete(
        f'/users/{user_resp.json()["id"]}',
    )

    assert response.status_code == 200
    response = client.get(
        f'/users/{user_resp.json()["id"]}'
    )
    assert response.status_code == 200
    assert response.json()["status"] == "INACTIVE"

# Test Deactivate a non existent user
def test_deactivating_a_non_existing_user(client):
    response = client.delete(
        f'/users/101010101'
    )
    assert response.status_code == 404