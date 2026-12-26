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

def test_create_project(client):

    user_resp = create_test_user(client)
    token = login_user(client)
    org_resp = create_test_org(client, token)
    org_idz = org_resp.json()["id"]

    project_resp = client.post(
        f'/organizations/{org_idz}/projects',
        json={
            "name": "Test Project",
            "description": "A test project",
            "status": "ACTIVE",
            "deadline": "2025-12-31T00:00:00"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    assert project_resp.status_code == 200
    data = project_resp.json()
    assert data["name"] == "Test Project"
    assert data["organization_id"] == org_idz
    assert data["owner_id"] == user_resp.json()["id"]
    assert data["status"] == "ACTIVE"

def test_list_projects(client):

    user_resp = create_test_user(client)
    token = login_user(client)
    org_resp = create_test_org(client, token)
    org_idz = org_resp.json()["id"]

    client.post(
        f'/organizations/{org_idz}/projects',
        json={
            "name": "Test Project 1",
            "description": "Project 1",
            "status": "ACTIVE",
            "deadline": "2025-12-31T00:00:00"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    client.post(
        f'/organizations/{org_idz}/projects',
        json={
            "name": "Test Project 2",
            "description": "Project 2",
            "status": "ACTIVE",
            "deadline": "2025-12-31T00:00:00"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    response = client.get(
        f'/organizations/{org_idz}/projects',
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert len(response.json()) >= 2

def test_non_member_cannot_list_projects(client):

    user_resp = create_test_user(client)
    token = login_user(client)
    org_resp = create_test_org(client, token)
    org_idz = org_resp.json()["id"]

    another_resp = create_test_user(client, "another@test.com")
    another_token = login_user(client, "another@test.com")

    response = client.get(
        f'/organizations/{org_idz}/projects',
        headers={"Authorization": f"Bearer {another_token}"}
    )
    assert response.status_code == 403

def test_get_project_by_id(client):

    user_resp = create_test_user(client)
    token = login_user(client)
    org_resp = create_test_org(client, token)
    org_idz = org_resp.json()["id"]

    project_resp = client.post(
        f'/organizations/{org_idz}/projects',
        json={
            "name": "GetByID Project",
            "description": "Project to get by ID",
            "status": "ACTIVE",
            "deadline": "2025-12-31T00:00:00"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    proj_id = project_resp.json()["id"]
    response = client.get(
        f'/projects/{proj_id}',
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["name"] == "GetByID Project"