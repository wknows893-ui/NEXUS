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

def test_owner_membership_create(client):

    user_resp = create_test_user(client)
    token = login_user(client)
    org_resp = create_test_org(client, token)
    org_idz = org_resp.json()["id"]
    mem_resp = client.get(
        f'/organizations/{org_idz}/members',
        headers = {
            "Authorization" : f"Bearer {token}"
        }
    )

    assert mem_resp.status_code == 200
    members = mem_resp.json()
    assert members[0]["user_id"] == user_resp.json()["id"]
    assert members[0]["role"] == "OWNER"

def test_member_membership_create(client):

    user_resp = create_test_user(client)
    token = login_user(client)
    org_resp = create_test_org(client, token)
    org_idz = org_resp.json()["id"]
    mem_resp = client.get(
        f'/organizations/{org_idz}/members',
        headers = {
            "Authorization" : f"Bearer {token}"
        }
    )
    assert mem_resp.status_code == 200
    members = mem_resp.json()
    assert members[0]["user_id"] == user_resp.json()["id"]

    new_mem = create_test_user(client, "wknows893@gmail.com")
    new_tok = login_user(client, "wknows893@gmail.com")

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

def test_non_owner_cannot_add_member(client):

    org_creator_resp = create_test_user(client)
    token = login_user(client)
    org_resp = create_test_org(client, token)
    org_idz = org_resp.json()["id"]

    another_resp = create_test_user(client, "another@test.com")
    another_token = login_user(client, "another@test.com")

    client.post(
        f'/organizations/{org_idz}/members',
        json={
            "user_id": another_resp.json()["id"],
            "role": "MEMBER"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    response = client.post(
        f'/organizations/{org_idz}/members',
        json={
            "user_id": another_resp.json()["id"],
            "role": "MEMBER"
        },
        headers={"Authorization": f"Bearer {another_token}"}
    )
    assert response.status_code == 403

def test_duplicate_member_addition(client):

    user_resp = create_test_user(client)
    token = login_user(client)
    org_resp = create_test_org(client, token)
    org_idz = org_resp.json()["id"]

    new_mem = create_test_user(client, "duplicate@test.com")
    new_tok = login_user(client, "duplicate@test.com")

    client.post(
        f'/organizations/{org_idz}/members',
        json={
            "user_id": new_mem.json()["id"],
            "role": "MEMBER"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    response = client.post(
        f'/organizations/{org_idz}/members',
        json={
            "user_id": new_mem.json()["id"],
            "role": "MEMBER"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 400
    assert response.json()['detail'] == "Given user is already a member of this Organization !!"

def test_non_member_cannot_list_members(client):

    user_resp = create_test_user(client)
    token = login_user(client)
    org_resp = create_test_org(client, token)
    org_idz = org_resp.json()["id"]

    response = client.get(
        f'/organizations/{org_idz}/members',
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    members = response.json()
    assert members[0]["user_id"] == user_resp.json()["id"]

def test_list_members_after_adding(client):

    user_resp = create_test_user(client)
    token = login_user(client)
    org_resp = create_test_org(client, token)
    org_idz = org_resp.json()["id"]

    new_mem = create_test_user(client, "listmember@test.com")
    new_tok = login_user(client, "listmember@test.com")

    client.post(
        f'/organizations/{org_idz}/members',
        json={
            "user_id": new_mem.json()["id"],
            "role": "MEMBER"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    mem_resp = client.get(
        f'/organizations/{org_idz}/members',
        headers={"Authorization": f"Bearer {token}"}
    )
    assert mem_resp.status_code == 200
    member_ids = [m["user_id"] for m in mem_resp.json()]
    assert new_mem.json()["id"] in member_ids