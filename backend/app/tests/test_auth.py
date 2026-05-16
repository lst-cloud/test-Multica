import pytest
from datetime import datetime, timezone

from app.core.security import decode_token, create_tokens
from app.models.user import User


class TestWxLogin:
    def test_wx_login_creates_user(self, client, db_session):
        """First-time login should create a new user and return tokens."""
        response = client.post("/api/auth/wx-login", json={"code": "test_code_123"})
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
        assert data["expires_in"] > 0

        # Verify user created in DB
        payload = decode_token(data["access_token"])
        user = db_session.query(User).filter(User.openid == payload.sub).first()
        assert user is not None
        assert user.last_login_at is not None

    def test_wx_login_existing_user(self, client, db_session):
        """Existing user login should update last_login_at, not create duplicate."""
        # First login
        response1 = client.post("/api/auth/wx-login", json={"code": "same_code"})
        data1 = response1.json()
        payload1 = decode_token(data1["access_token"])
        openid = payload1.sub

        user1 = db_session.query(User).filter(User.openid == openid).first()
        first_login_time = user1.last_login_at

        # Second login with same code
        response2 = client.post("/api/auth/wx-login", json={"code": "same_code"})
        assert response2.status_code == 200
        data2 = response2.json()
        payload2 = decode_token(data2["access_token"])
        assert payload2.sub == openid

        users = db_session.query(User).filter(User.openid == openid).all()
        assert len(users) == 1
        assert users[0].last_login_at >= first_login_time

    def test_wx_login_different_users(self, client, db_session):
        """Different codes should create different users."""
        response1 = client.post("/api/auth/wx-login", json={"code": "code_a"})
        response2 = client.post("/api/auth/wx-login", json={"code": "code_b"})

        payload1 = decode_token(response1.json()["access_token"])
        payload2 = decode_token(response2.json()["access_token"])

        assert payload1.sub != payload2.sub

        users = db_session.query(User).all()
        assert len(users) == 2


class TestTokenRefresh:
    def test_refresh_token(self, client, db_session):
        """Valid refresh token should return new access and refresh tokens."""
        login_response = client.post("/api/auth/wx-login", json={"code": "refresh_test"})
        refresh_token = login_response.json()["refresh_token"]

        response = client.post("/api/auth/refresh", json={"refresh_token": refresh_token})
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data

        # New tokens should be valid
        access_payload = decode_token(data["access_token"])
        assert access_payload.type == "access"
        refresh_payload = decode_token(data["refresh_token"])
        assert refresh_payload.type == "refresh"

    def test_refresh_with_invalid_token(self, client):
        """Invalid refresh token should return 401."""
        response = client.post("/api/auth/refresh", json={"refresh_token": "invalid_token"})
        assert response.status_code == 401

    def test_refresh_with_access_token(self, client, db_session):
        """Using access token as refresh token should return 401."""
        login_response = client.post("/api/auth/wx-login", json={"code": "wrong_type"})
        access_token = login_response.json()["access_token"]

        response = client.post("/api/auth/refresh", json={"refresh_token": access_token})
        assert response.status_code == 401


class TestJwtMiddleware:
    def test_protected_endpoint_with_valid_token(self, client, db_session):
        """Accessing protected endpoint with valid token should succeed."""
        login_response = client.post("/api/auth/wx-login", json={"code": "protected_test"})
        access_token = login_response.json()["access_token"]

        response = client.get(
            "/api/auth/me",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "openid" in data
        assert "id" in data

    def test_protected_endpoint_without_token(self, client):
        """Accessing protected endpoint without token should return 401."""
        response = client.get("/api/auth/me")
        assert response.status_code == 401

    def test_protected_endpoint_with_invalid_token(self, client):
        """Accessing protected endpoint with invalid token should return 401."""
        response = client.get(
            "/api/auth/me",
            headers={"Authorization": "Bearer invalid_token"},
        )
        assert response.status_code == 401

    def test_protected_endpoint_with_refresh_token(self, client, db_session):
        """Using refresh token on protected endpoint should return 401."""
        login_response = client.post("/api/auth/wx-login", json={"code": "refresh_on_access"})
        refresh_token = login_response.json()["refresh_token"]

        response = client.get(
            "/api/auth/me",
            headers={"Authorization": f"Bearer {refresh_token}"},
        )
        assert response.status_code == 401


class TestSecurity:
    def test_create_tokens(self):
        """Token creation should produce valid access and refresh tokens."""
        access_token, refresh_token = create_tokens("test_openid")

        access_payload = decode_token(access_token)
        assert access_payload.sub == "test_openid"
        assert access_payload.type == "access"
        assert access_payload.exp is not None

        refresh_payload = decode_token(refresh_token)
        assert refresh_payload.sub == "test_openid"
        assert refresh_payload.type == "refresh"
        assert refresh_payload.exp is not None

    def test_decode_invalid_token(self):
        """Decoding invalid token should return None."""
        assert decode_token("totally_invalid") is None
