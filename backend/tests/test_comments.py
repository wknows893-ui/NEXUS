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

def test_create_comment(client):

    user_resp = create_test_user(client)
    token = login_user(client)
    org_resp = create_test_org(client, token)
    org_idz = org_resp.json()["id"]

    project_resp = client.post(
        f'/organizations/{org_idz}/projects',
        json={
            "name": "Comment Project",
            "description": "Project for comments",
            "status": "ACTIVE",
            "deadline": "2025-12-31T00:00:00"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    project_id = project_resp.json()["id"]
    task_resp = client.post(
        f'/projects/{project_id}/tasks',
        json={
            "title": "Comment Task",
            "description": "Task for comments",
            "status": "ACTIVE",
            "priority": "MEDIUM",
            "due_date": "2025-12-31T00:00:00"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    task_id = task_resp.json()["id"]

    comment_resp = client.post(
        f'/task/{task_id}/comments',
        json={"content": "This is a test comment"},
        headers={"Authorization": f"Bearer {token}"}
    )

    assert comment_resp.status_code == 200
    data = comment_resp.json()
    assert data["content"] == "This is a test comment"
    assert data["task_id"] == task_id
    assert data["author_id"] == user_resp.json()["id"]

def test_list_comments(client):

    user_resp = create_test_user(client)
    token = login_user(client)
    org_resp = create_test_org(client, token)
    org_idz = org_resp.json()["id"]

    project_resp = client.post(
        f'/organizations/{org_idz}/projects',
        json={
            "name": "Comment Project",
            "description": "Project for comments",
            "status": "ACTIVE",
            "deadline": "2025-12-31T00:00:00"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    project_id = project_resp.json()["id"]
    task_resp = client.post(
        f'/projects/{project_id}/tasks',
        json={
            "title": "Comment Task",
            "description": "Task for comments",
            "status": "ACTIVE",
            "priority": "MEDIUM",
            "due_date": "2025-12-31T00:00:00"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    task_id = task_resp.json()["id"]

    client.post(
        f'/task/{task_id}/comments',
        json={"content": "First comment"},
        headers={"Authorization": f"Bearer {token}"}
    )

    client.post(
        f'/task/{task_id}/comments',
        json={"content": "Second comment"},
        headers={"Authorization": f"Bearer {token}"}
    )

    response = client.get(
        f'/task/{task_id}/comments',
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert len(response.json()) >= 2

def test_non_member_cannot_list_comments(client):

    user_resp = create_test_user(client)
    token = login_user(client)
    org_resp = create_test_org(client, token)
    org_idz = org_resp.json()["id"]

    project_resp = client.post(
        f'/organizations/{org_idz}/projects',
        json={
            "name": "Comment Project",
            "description": "Project for comments",
            "status": "ACTIVE",
            "deadline": "2025-12-31T00:00:00"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    project_id = project_resp.json()["id"]
    task_resp = client.post(
        f'/projects/{project_id}/tasks',
        json={
            "title": "Comment Task",
            "description": "Task for comments",
            "status": "ACTIVE",
            "priority": "MEDIUM",
            "due_date": "2025-12-31T00:00:00"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    task_id = task_resp.json()["id"]

    another_resp = create_test_user(client, "another@test.com")
    another_token = login_user(client, "another@test.com")

    response = client.get(
        f'/task/{task_id}/comments',
        headers={"Authorization": f"Bearer {another_token}"}
    )
    assert response.status_code == 401

def test_get_comment_by_task(client):

    user_resp = create_test_user(client)
    token = login_user(client)
    org_resp = create_test_org(client, token)
    org_idz = org_resp.json()["id"]

    project_resp = client.post(
        f'/organizations/{org_idz}/projects',
        json={
            "name": "Comment Project",
            "description": "Project for comments",
            "status": "ACTIVE",
            "deadline": "2025-12-31T00:00:00"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    project_id = project_resp.json()["id"]
    task_resp = client.post(
        f'/projects/{project_id}/tasks',
        json={
            "title": "Comment Task",
            "description": "Task for comments",
            "status": "ACTIVE",
            "priority": "MEDIUM",
            "due_date": "2025-12-31T00:00:00"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    task_id = task_resp.json()["id"]

    comment_resp = client.post(
        f'/task/{task_id}/comments',
        json={"content": "Test comment for retrieval"},
        headers={"Authorization": f"Bearer {token}"}
    )

    comment_id = comment_resp.json()["id"]
    response = client.get(
        f'/task/{task_id}/comments',
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    comment_ids = [c["id"] for c in response.json()]
    assert comment_id in comment_ids