"""
Example test file for the authentication system.

Install pytest and httpx:
    pip install pytest pytest-asyncio httpx

Run tests:
    pytest test_auth.py -v
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from userauth.main import app, get_db
from userauth.database import Base
from userauth.models import User
from userauth.auth import hash_password

# Test database
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

@pytest.fixture(scope="function")
def setup_test_db():
    """Create test database tables before each test."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

class TestRegistration:
    def test_register_new_user(self, setup_test_db):
        """Test successful user registration."""
        response = client.post(
            "/register",
            json={
                "username": "testuser",
                "email": "test@example.com",
                "password": "testpass123"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "testuser"
        assert data["email"] == "test@example.com"
        assert data["role"] == "user"

    def test_register_duplicate_username(self, setup_test_db):
        """Test registration with duplicate username."""
        # Register first user
        client.post(
            "/register",
            json={
                "username": "john",
                "email": "john@example.com",
                "password": "pass123"
            }
        )
        
        # Try to register with same username
        response = client.post(
            "/register",
            json={
                "username": "john",
                "email": "john2@example.com",
                "password": "pass456"
            }
        )
        assert response.status_code == 400
        assert "already registered" in response.json()["detail"]

    def test_register_invalid_email(self, setup_test_db):
        """Test registration with invalid email."""
        response = client.post(
            "/register",
            json={
                "username": "testuser",
                "email": "invalid-email",
                "password": "testpass123"
            }
        )
        assert response.status_code == 422  # Validation error

class TestLogin:
    def test_login_success(self, setup_test_db):
        """Test successful login."""
        # Register user first
        client.post(
            "/register",
            json={
                "username": "loginuser",
                "email": "login@example.com",
                "password": "loginpass123"
            }
        )
        
        # Login
        response = client.post(
            "/login",
            data={
                "username": "loginuser",
                "password": "loginpass123"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_login_invalid_password(self, setup_test_db):
        """Test login with invalid password."""
        # Register user
        client.post(
            "/register",
            json={
                "username": "user",
                "email": "user@example.com",
                "password": "correctpass"
            }
        )
        
        # Try login with wrong password
        response = client.post(
            "/login",
            data={
                "username": "user",
                "password": "wrongpass"
            }
        )
        assert response.status_code == 401
        assert "Incorrect" in response.json()["detail"]

    def test_login_nonexistent_user(self, setup_test_db):
        """Test login with non-existent user."""
        response = client.post(
            "/login",
            data={
                "username": "nonexistent",
                "password": "anypass"
            }
        )
        assert response.status_code == 401

class TestProtectedRoutes:
    def test_protected_route_without_token(self, setup_test_db):
        """Test accessing protected route without token."""
        response = client.get("/protected")
        assert response.status_code == 403

    def test_protected_route_with_valid_token(self, setup_test_db):
        """Test accessing protected route with valid token."""
        # Register and login
        client.post(
            "/register",
            json={
                "username": "protecteduser",
                "email": "protected@example.com",
                "password": "pass123"
            }
        )
        
        login_response = client.post(
            "/login",
            data={
                "username": "protecteduser",
                "password": "pass123"
            }
        )
        token = login_response.json()["access_token"]
        
        # Access protected route
        response = client.get(
            "/protected",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "authenticated" in data["message"]

    def test_protected_route_with_invalid_token(self, setup_test_db):
        """Test accessing protected route with invalid token."""
        response = client.get(
            "/protected",
            headers={"Authorization": "Bearer invalid_token"}
        )
        assert response.status_code == 401

class TestAdminRoutes:
    def test_admin_route_as_regular_user(self, setup_test_db):
        """Test accessing admin route as regular user."""
        # Register and login as regular user
        client.post(
            "/register",
            json={
                "username": "regularuser",
                "email": "regular@example.com",
                "password": "pass123"
            }
        )
        
        login_response = client.post(
            "/login",
            data={
                "username": "regularuser",
                "password": "pass123"
            }
        )
        token = login_response.json()["access_token"]
        
        # Try to access admin route
        response = client.get(
            "/admin",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 403
        assert "Admin" in response.json()["detail"]

    def test_get_current_user(self, setup_test_db):
        """Test getting current user information."""
        # Register and login
        client.post(
            "/register",
            json={
                "username": "meuser",
                "email": "me@example.com",
                "password": "pass123"
            }
        )
        
        login_response = client.post(
            "/login",
            data={
                "username": "meuser",
                "password": "pass123"
            }
        )
        token = login_response.json()["access_token"]
        
        # Get current user
        response = client.get(
            "/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "meuser"
        assert data["email"] == "me@example.com"

class TestHealthCheck:
    def test_health_check(self, setup_test_db):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

class TestRoot:
    def test_root_endpoint(self, setup_test_db):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "endpoints" in data

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
