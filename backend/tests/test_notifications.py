from conftest import client

def create_test_user(client, email="deewakar@2008.com"):
    response = client.post(
        '/users/',
        json={
            "name": "Deewakar",
            "email": email,
            "password": "string"
        }
    )
    return response

def login_user(client, email="deewakar@2008.com", password="string"):
    response = client.post('/auth/login', json={"email": email, "password": password})
    assert response.status_code == 200
    return response.json()['access_token']

def create_test_org(client, token, name="Test Org", slug="test-org", description="Test description"):
    return client.post(
        '/organizations/',
        json={"name": name, "slug": slug, "description": description},
        headers={"Authorization": f"Bearer {token}"}
    )

def test_get_notifications(client):

    user_resp = create_test_user(client)
    token = login_user(client)
    org_resp = create_test_org(client, token)
    org_idz = org_resp.json()["id"]

    # Create some activities to trigger notifications
    client.post(
        f'/organizations/{org_idz}/channels',
        json={"name": "Test Channel", "description": "A test channel", "is_private": False},
        headers={"Authorization": f"Bearer {token}"}
    )

    # Login as another user to get notifications
    another_resp = create_test_user(client, "another@test.com")
    another_token = login_user(client, "another@test.com")

    notifications_resp = client.get(
        '/users/me/notifications',
        headers={"Authorization": f"Bearer {another_token}"}
    )

    assert notifications_resp.status_code == 200
    notifications = notifications_resp.json()
    assert len(notifications) >= 0