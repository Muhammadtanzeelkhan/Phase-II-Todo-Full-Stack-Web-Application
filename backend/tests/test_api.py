"""
Basic API endpoint tests for the Todo Backend API.

These tests demonstrate how to test the API endpoints.
To run: pytest backend/tests/test_api.py -v

Note: These tests require a running database and valid JWT tokens.
For integration testing, consider using pytest fixtures with test database.
"""
import pytest
from httpx import AsyncClient
from fastapi import status
import jwt
from datetime import datetime, timedelta

from main import app
from config import get_settings

settings = get_settings()


def create_test_token(user_id: str) -> str:
    """Create a test JWT token for authentication."""
    payload = {
        "sub": user_id,
        "exp": datetime.utcnow() + timedelta(hours=1),
    }
    return jwt.encode(payload, settings.BETTER_AUTH_SECRET, algorithm="HS256")


@pytest.mark.asyncio
async def test_health_check():
    """Test the health check endpoint."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/health")
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == {"status": "healthy"}


@pytest.mark.asyncio
async def test_root_endpoint():
    """Test the root endpoint."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["message"] == "Todo Backend API"
        assert data["version"] == "1.0.0"
        assert data["status"] == "running"


@pytest.mark.asyncio
async def test_list_tasks_without_auth():
    """Test that listing tasks without authentication returns 401."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/api/user123/tasks")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_create_task_without_auth():
    """Test that creating a task without authentication returns 401."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/api/user123/tasks",
            json={"title": "Test task"}
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_list_tasks_with_auth():
    """Test listing tasks with valid authentication."""
    user_id = "test_user_123"
    token = create_test_token(user_id)

    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get(
            f"/api/{user_id}/tasks",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == status.HTTP_200_OK
        assert isinstance(response.json(), list)


@pytest.mark.asyncio
async def test_create_task_with_auth():
    """Test creating a task with valid authentication."""
    user_id = "test_user_123"
    token = create_test_token(user_id)

    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            f"/api/{user_id}/tasks",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "title": "Test task",
                "description": "This is a test task"
            }
        )
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["title"] == "Test task"
        assert data["description"] == "This is a test task"
        assert data["completed"] is False
        assert data["user_id"] == user_id
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data


@pytest.mark.asyncio
async def test_create_task_validation():
    """Test that creating a task without required fields returns 422."""
    user_id = "test_user_123"
    token = create_test_token(user_id)

    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            f"/api/{user_id}/tasks",
            headers={"Authorization": f"Bearer {token}"},
            json={}  # Missing required 'title' field
        )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


@pytest.mark.asyncio
async def test_user_isolation():
    """Test that users cannot access other users' tasks."""
    user1_id = "user_1"
    user2_id = "user_2"
    token = create_test_token(user1_id)

    async with AsyncClient(app=app, base_url="http://test") as client:
        # Try to access user2's tasks with user1's token
        response = await client.get(
            f"/api/{user2_id}/tasks",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.asyncio
async def test_invalid_token():
    """Test that invalid JWT tokens are rejected."""
    user_id = "test_user_123"
    invalid_token = "invalid.jwt.token"

    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get(
            f"/api/{user_id}/tasks",
            headers={"Authorization": f"Bearer {invalid_token}"}
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_expired_token():
    """Test that expired JWT tokens are rejected."""
    user_id = "test_user_123"
    payload = {
        "sub": user_id,
        "exp": datetime.utcnow() - timedelta(hours=1),  # Expired 1 hour ago
    }
    expired_token = jwt.encode(payload, settings.BETTER_AUTH_SECRET, algorithm="HS256")

    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get(
            f"/api/{user_id}/tasks",
            headers={"Authorization": f"Bearer {expired_token}"}
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_task_status_filter():
    """Test filtering tasks by status."""
    user_id = "test_user_123"
    token = create_test_token(user_id)

    async with AsyncClient(app=app, base_url="http://test") as client:
        # Test with different status filters
        for status_filter in ["all", "pending", "completed"]:
            response = await client.get(
                f"/api/{user_id}/tasks?status={status_filter}",
                headers={"Authorization": f"Bearer {token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            assert isinstance(response.json(), list)
