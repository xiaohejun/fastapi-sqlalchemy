import logging
logger = logging.getLogger(__name__)

async def test_create_user(async_client):
    response = await async_client.post("/users/add")
    assert response.status_code == 201
    user = response.json()
    assert "id" in user
    assert "username" in user
    assert "password_hash" in user
    assert user["username"].startswith("test_user")