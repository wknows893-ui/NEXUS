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

def test_create_channel_membership(client):

    user_resp = create_test_user(client)
    token = login_user(client)
    org_resp = create_test_org(client, token)
    org_idz = org_resp.json()["id"]

    channel_resp = client.post(
        f'/organizations/{org_idz}/channels',
        json={"name": "Test Channel", "description": "A test channel", "is_private": False},
        headers={"Authorization": f"Bearer {token}"}
    )

    channel_id = channel_resp.json()["id"]

    new_mem = create_test_user(client, "wknows893@gmail.com")

    new_mem_resp = client.post(
        f'/organizations/{org_idz}/members',
        json = {
            "user_id" : f"{new_mem.json()["id"]}",
            "role" : "MEMBER"
        },
        headers={
            "Authorization" : f"Bearer {token}"
        }
    )
    assert new_mem_resp.status_code == 200
    assert new_mem_resp.json()["role"] == "MEMBER"

    mem_resp = client.post(
        f'/channels/{channel_id}/members',
        json={"user_id": new_mem.json()["id"], "role": "MEMBER"},
        headers={"Authorization": f"Bearer {token}"}
    )

    assert mem_resp.status_code == 200
    assert mem_resp.json()["role"] == "MEMBER"

def test_list_channel_memberships(client):

    user_resp = create_test_user(client)
    token = login_user(client)
    org_resp = create_test_org(client, token)
    org_idz = org_resp.json()["id"]

    client.post(
        f'/organizations/{org_idz}/channels',
        json={"name": "Channel 1", "description": "First channel", "is_private": False},
        headers={"Authorization": f"Bearer {token}"}
    )

    channel_resp = client.post(
        f'/organizations/{org_idz}/channels',
        json={"name": "Channel 2", "description": "Second channel", "is_private": False},
        headers={"Authorization": f"Bearer {token}"}
    )

    ch1_id = channel_resp.json()["id"] if False else None

    memberships_resp = client.get(
        f'/channels/{channel_resp.json()["id"]}/members',
        headers={"Authorization": f"Bearer {token}"}
    )

    assert memberships_resp.status_code == 200

def test_non_owner_cannot_add_channel_member(client):

    org_creator_resp = create_test_user(client)
    token = login_user(client)
    org_resp = create_test_org(client, token)
    org_idz = org_resp.json()["id"]

    another_resp = create_test_user(client, "another@test.com")
    another_token = login_user(client, "another@test.com")

    client.post(
        f'/organizations/{org_idz}/channels',
        json={"name": "Test Channel", "description": "A test channel", "is_private": False},
        headers={"Authorization": f"Bearer {another_token}"}
    )

    channel_resp = client.post(
        f'/organizations/{org_idz}/channels',
        json={"name": "Test Channel 2", "description": "A test channel", "is_private": False},
        headers={"Authorization": f"Bearer {token}"}
    )
    channel_id = channel_resp.json()["id"]

    response = client.post(
        f'/channels/{channel_id}/members',
        json={"user_id": another_resp.json()["id"], "role": "MEMBER"},
        headers={"Authorization": f"Bearer {another_token}"}
    )
    assert response.status_code == 403

def test_duplicate_channel_member(client):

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
        f'/channels/{channel_id}/members',
        json={"user_id": user_resp.json()["id"], "role": "MEMBER"},
        headers={"Authorization": f"Bearer {token}"}
    )

    response = client.post(
        f'/channels/{channel_id}/members',
        json={"user_id": user_resp.json()["id"], "role": "MEMBER"},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 400