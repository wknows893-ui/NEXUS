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

def test_get_activities(client):

    user_resp = create_test_user(client)
    token = login_user(client)
    org_resp = create_test_org(client, token)
    org_idz = org_resp.json()["id"]

    activities_resp = client.get(
        f'/organizations/{org_idz}/activities',
        headers={"Authorization": f"Bearer {token}"}
    )

    assert activities_resp.status_code == 200
    activities = activities_resp.json()
    assert len(activities) >= 0