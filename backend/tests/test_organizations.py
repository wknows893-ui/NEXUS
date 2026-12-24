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

# Test organization creation
def test_create_organization(client):
    user_resp = create_test_user(client)
    assert user_resp.status_code == 200

    token = login_user(client)
    org_resp = create_test_org(client, token)

    assert org_resp.status_code == 200
    data = org_resp.json()

    assert data["name"] == "Test Org"
    assert data["slug"] == "test-org"
    assert data["description"] == "Test description"
    assert data["owner_id"] == user_resp.json()["id"]
    assert "password_hash" not in data

# Test duplicate organization name
def test_create_duplicate_org_name(client):
    create_test_user(client)
    token = login_user(client)

    create_test_org(client, token, name="Duplicate Org", slug="dup-1")
    response = create_test_org(client, token, name="Duplicate Org", slug="dup-2")

    assert response.status_code == 400
    assert response.json()['detail'] == "Organization with such name already exists !! "

# Test duplicate organization slug
def test_create_duplicate_org_slug(client):
    create_test_user(client)
    token = login_user(client)

    create_test_org(client, token, name="Org 1", slug="unique-slug")
    response = create_test_org(client, token, name="Org 2", slug="unique-slug")

    assert response.status_code == 400
    assert response.json()['detail'] == "org with such slug already exists !!"

# Test retrieving an organization
def test_get_organization(client):
    user_resp = create_test_user(client)
    assert user_resp.status_code == 200

    token = login_user(client)
    org_resp = create_test_org(client, token, name="GetOrg", slug="get-org")
    org_id = org_resp.json()["id"]

    response = client.get(
        f'/organizations/{org_id}',
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    assert response.json()["name"] == "GetOrg"

# Test non-existent organization
def test_get_non_existent_organization(client):
    user_resp = create_test_user(client)
    assert user_resp.status_code == 200

    token = login_user(client)
    response = client.get(
        '/organizations/999999',
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 404

# Test updating organization (owner only)
def test_update_organization(client):
    user_resp = create_test_user(client)
    assert user_resp.status_code == 200

    token = login_user(client)
    org_resp = create_test_org(client, token, name="UpdatableOrg", slug="upd-org")
    org_id = org_resp.json()["id"]

    response = client.patch(
        f'/organizations/{org_id}',
        json={"name": "UpdatedName"},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    assert response.json()["name"] == "UpdatedName"

# Test non-owner cannot update organization
def test_update_organization_non_owner(client):
    another_resp = client.post(
        '/users/',
        json={
            "name": "Another User",
            "email": "another@test.com",
            "password": "string"
        }
    )
    assert another_resp.status_code == 200

    another_token = login_user(client, "another@test.com")

    org_resp = create_test_org(client, another_token, name="OwnerOrg", slug="owner-org")
    org_id = org_resp.json()["id"]

    user_resp = create_test_user(client)
    assert user_resp.status_code == 200

    token = login_user(client)

    response = client.patch(
        f'/organizations/{org_id}',
        json={"name": "UnauthorizedUpdate"},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 403