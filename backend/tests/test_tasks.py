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

def test_create_task(client):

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

    project_id = project_resp.json()["id"]

    task_resp = client.post(
        f'/projects/{project_id}/tasks',
        json={
            "title": "Test Task",
            "description": "A test task",
            "status": "TODO",
            "priority": "HIGH",
            "due_date": "2025-12-31T00:00:00"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    assert task_resp.status_code == 200
    data = task_resp.json()
    assert data["title"] == "Test Task"
    assert data["project_id"] == project_id
    assert data["status"] == "TODO"
    assert data["priority"] == "HIGH"
    assert data["creator_id"] == user_resp.json()["id"]

def test_list_tasks(client):

    user_resp = create_test_user(client)
    token = login_user(client)
    org_resp = create_test_org(client, token)
    org_idz = org_resp.json()["id"]

    project_resp = client.post(
        f'/organizations/{org_idz}/projects',
        json={
            "name": "Task Project",
            "description": "Project for tasks",
            "status": "ACTIVE",
            "deadline": "2025-12-31T00:00:00"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    project_id = project_resp.json()["id"]

    client.post(
        f'/projects/{project_id}/tasks',
        json={
            "title": "Task 1",
            "description": "First task",
            "status": "TODO",
            "priority": "HIGH",
            "due_date": "2025-12-31T00:00:00"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    client.post(
        f'/projects/{project_id}/tasks',
        json={
            "title": "Task 2",
            "description": "Second task",
            "status": "IN_PROGRESS",
            "priority": "MEDIUM",
            "due_date": "2025-12-31T00:00:00"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    response = client.get(
        f'/projects/{project_id}/tasks',
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert len(response.json()) >= 2

def test_non_member_cannot_list_tasks(client):

    user_resp = create_test_user(client)
    token = login_user(client)
    org_resp = create_test_org(client, token)
    org_idz = org_resp.json()["id"]

    project_resp = client.post(
        f'/organizations/{org_idz}/projects',
        json={
            "name": "Task Project",
            "description": "Project for tasks",
            "status": "ACTIVE",
            "deadline": "2025-12-31T00:00:00"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    project_id = project_resp.json()["id"]

    another_resp = create_test_user(client, "another@test.com")
    another_token = login_user(client, "another@test.com")

    response = client.get(
        f'/projects/{project_id}/tasks',
        headers={"Authorization": f"Bearer {another_token}"}
    )
    assert response.status_code == 401

def test_get_task_by_id(client):

    user_resp = create_test_user(client)
    token = login_user(client)
    org_resp = create_test_org(client, token)
    org_idz = org_resp.json()["id"]

    project_resp = client.post(
        f'/organizations/{org_idz}/projects',
        json={
            "name": "Task Get Project",
            "description": "Project for getting task",
            "status": "ACTIVE",
            "deadline": "2025-12-31T00:00:00"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    project_id = project_resp.json()["id"]

    task_resp = client.post(
        f'/projects/{project_id}/tasks',
        json={
            "title": "Get Task",
            "description": "Task to get by ID",
            "status": "TODO",
            "priority": "HIGH",
            "due_date": "2025-12-31T00:00:00"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    task_id = task_resp.json()["id"]
    response = client.get(
        f'/tasks/{task_id}',
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Get Task"