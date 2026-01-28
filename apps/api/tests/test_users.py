"""
Tests for user-related endpoints.
"""

from fastapi import status


class TestUserRegistration:
    """Tests for user registration."""

    def test_register_user_success(self, client):
        """Test successful user registration."""
        user_data = {
            "email": "newuser@example.com",
            "password": "securepassword123",
            "full_name": "New User",
        }
        response = client.post("/api/v1/auth/register", json=user_data)
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["email"] == user_data["email"]
        assert "password" not in data

    def test_register_duplicate_email(self, client):
        """Test registration with duplicate email fails."""
        user_data = {
            "email": "duplicate@example.com",
            "password": "securepassword123",
            "full_name": "First User",
        }
        # First registration
        client.post("/api/v1/auth/register", json=user_data)

        # Second registration with same email
        response = client.post("/api/v1/auth/register", json=user_data)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_register_invalid_email(self, client):
        """Test registration with invalid email fails."""
        user_data = {
            "email": "invalid-email",
            "password": "securepassword123",
            "full_name": "Test User",
        }
        response = client.post("/api/v1/auth/register", json=user_data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


class TestUserAuthentication:
    """Tests for user authentication."""

    def test_login_success(self, client):
        """Test successful login."""
        # Register user first
        user_data = {
            "email": "logintest@example.com",
            "password": "securepassword123",
            "full_name": "Login Test",
        }
        client.post("/api/v1/auth/register", json=user_data)

        # Login
        login_data = {
            "username": user_data["email"],
            "password": user_data["password"],
        }
        response = client.post("/api/v1/auth/login", data=login_data)
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_login_wrong_password(self, client):
        """Test login with wrong password fails."""
        # Register user first
        user_data = {
            "email": "wrongpass@example.com",
            "password": "correctpassword",
            "full_name": "Wrong Pass Test",
        }
        client.post("/api/v1/auth/register", json=user_data)

        # Login with wrong password
        login_data = {
            "username": user_data["email"],
            "password": "wrongpassword",
        }
        response = client.post("/api/v1/auth/login", data=login_data)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_login_nonexistent_user(self, client):
        """Test login with nonexistent user fails."""
        login_data = {
            "username": "nonexistent@example.com",
            "password": "anypassword",
        }
        response = client.post("/api/v1/auth/login", data=login_data)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


class TestUserProfile:
    """Tests for user profile endpoints."""

    def test_get_current_user(self, client, auth_headers):
        """Test getting current user profile."""
        response = client.get("/api/v1/users/me", headers=auth_headers)
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "email" in data
        assert "id" in data

    def test_get_current_user_unauthorized(self, client):
        """Test getting current user without auth fails."""
        response = client.get("/api/v1/users/me")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
