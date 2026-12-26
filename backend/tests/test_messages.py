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

def create_test_org(client, token, name="Test Org", slug="test-org", description="Test description"):
    return client.post(
        '/organizations/',
        json={"name": name, "slug": slug, "description": description},
        headers={"Authorization": f"Bearer {token}"}
    )

def login_user(client, email="deewakar@2008.com", password="string"):
    response = client.post('/auth/login', json={"email": email, "password": password})
    assert response.status_code == 200
    return response.json()['access_token']

def test_create_message(client):

    user_resp = create_test_user(client)
    token = login_user(client)
    org_resp = create_test_org(client, token)
    org_idz = org_resp.json()["id"]

    client.post(
        f'/organizations/{org_idz}/channels',
        json={"name": "Test Channel", "description": "A test channel", "is_private": False},
        headers={"Authorization": f"Bearer {token}"}
    )

    channel_resp = client.post(
        f'/organizations/{org_idz}/channels',
        json={"name": "Test Channel 2", "description": "A test channel", "is_private": False},
        headers={"Authorization": f"Bearer {token}"}
    )
    channel_id = channel_resp.json()["id"]

    message_resp = client.post(
        f'/channels/{channel_id}/messages',
        json={"content": "Hello, this is a test message"},
        headers={"Authorization": f"Bearer {token}"}
    )

    assert message_resp.status_code == 200
    data = message_resp.json()
    assert data["content"] == "Hello, this is a test message"
    assert data["channel_id"] == channel_id
    assert data["sender_id"] == user_resp.json()["id"]

def test_list_messages(client):

    user_resp = create_test_user(client)
    token = login_user(client)
    org_resp = create_test_org(client, token)
    org_idz = org_resp.json()["id"]

    client.post(
        f'/organizations/{org_idz}/channels',
        json={"name": "Test Channel", "description": "A test channel", "is_private": False},
        headers={"Authorization": f"Bearer {token}"}
    )

    channel_resp = client.post(
        f'/organizations/{org_idz}/channels',
        json={"name": "Test Channel 2", "description": "A test channel", "is_private": False},
        headers={"Authorization": f"Bearer {token}"}
    )
    channel_id = channel_resp.json()["id"]

    client.post(
        f'/channels/{channel_id}/messages',
        json={"content": "First message"},
        headers={"Authorization": f"Bearer {token}"}
    )

    client.post(
        f'/channels/{channel_id}/messages',
        json={"content": "Second message"},
        headers={"Authorization": f"Bearer {token}"}
    )

    response = client.get(
        f'/channels/{channel_id}/messages',
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert len(response.json()) >= 2

def test_non_member_cannot_list_messages(client):

    user_resp = create_test_user(client)
    token = login_user(client)
    org_resp = create_test_org(client, token)
    org_idz = org_resp.json()["id"]

    client.post(
        f'/organizations/{org_idz}/channels',
        json={"name": "Test Channel", "description": "A test channel", "is_private": False},
        headers={"Authorization": f"Bearer {token}"}
    )

    channel_resp = client.post(
        f'/organizations/{org_idz}/channels',
        json={"name": "Test Channel 2", "description": "A test channel", "is_private": False},
        headers={"Authorization": f"Bearer {token}"}
    )
    channel_id = channel_resp.json()["id"]

    another_resp = create_test_user(client, "another@test.com")
    another_token = login_user(client, "another@test.com")

    response = client.get(
        f'/channels/{channel_id}/messages',
        headers={"Authorization": f"Bearer {another_token}"}
    )
    assert response.status_code == 400