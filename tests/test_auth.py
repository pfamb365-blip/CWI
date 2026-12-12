from unittest.mock import patch

import pytest

from auth import (SupabaseConfig, SupabaseError, access_token, config_from_secrets,
                  sign_in, sign_out, sign_up)

CONFIG = SupabaseConfig("https://project.supabase.co", "anon-key")


class Response:
    def __init__(self, data=None, status_code=200):
        self.data = data or {}
        self.status_code = status_code

    def json(self):
        return self.data


def auth_response(email="writer@example.com"):
    return {
        "user": {"id": "user-123", "email": email},
        "access_token": "access-token",
        "refresh_token": "refresh-token",
        "expires_in": 3600,
    }


def test_supabase_credentials_are_read_only_from_streamlit_secrets():
    assert config_from_secrets({}) is None
    with pytest.raises(SupabaseError, match="Set both"):
        config_from_secrets({"SUPABASE_URL": "https://project.supabase.co"})
    assert config_from_secrets({
        "SUPABASE_URL": "https://project.supabase.co",
        "SUPABASE_ANON_KEY": "anon-key",
    }) == CONFIG


def test_config_rejects_a_service_role_key():
    with pytest.raises(SupabaseError, match="anon/publishable"):
        SupabaseConfig("https://project.supabase.co", "service_role-secret")


def test_signup_and_login_use_supabase_email_password_auth():
    with patch("auth.requests.post", return_value=Response(auth_response())) as post:
        user = sign_up(CONFIG, " writer@example.com ", "correct horse battery")
        logged_in = sign_in(CONFIG, "writer@example.com", "correct horse battery")

    assert user["user_id"] == logged_in["user_id"] == "user-123"
    assert user["email"] == "writer@example.com"
    assert post.call_count == 2
    assert post.call_args_list[0].args[0].endswith("/auth/v1/signup")
    assert post.call_args_list[0].kwargs["json"] == {
        "email": "writer@example.com", "password": "correct horse battery",
    }
    assert post.call_args_list[1].args[0].endswith("/auth/v1/token")
    assert post.call_args_list[1].kwargs["params"] == {"grant_type": "password"}


def test_signup_without_an_auth_session_requires_email_confirmation():
    with patch("auth.requests.post", return_value=Response({"user": {"id": "user-123"}})):
        assert sign_up(CONFIG, "writer@example.com", "password") is None


def test_auth_errors_are_shown_without_sending_password_elsewhere():
    response = Response({"msg": "Invalid login credentials"}, status_code=400)
    with patch("auth.requests.post", return_value=response):
        with pytest.raises(SupabaseError, match="Invalid login credentials"):
            sign_in(CONFIG, "writer@example.com", "incorrect")


def test_expiring_access_token_is_refreshed_in_place(monkeypatch):
    user = {**auth_response(), "user_id": "user-123", "expires_at": 0}
    monkeypatch.setattr("auth.time.time", lambda: 1000)
    refreshed = {
        "user": {"id": "user-123", "email": "writer@example.com"},
        "access_token": "new-access",
        "refresh_token": "new-refresh",
        "expires_in": 3600,
    }
    with patch("auth.requests.post", return_value=Response(refreshed)) as post:
        assert access_token(CONFIG, user) == "new-access"
    assert user["refresh_token"] == "new-refresh"
    assert post.call_args.kwargs["params"] == {"grant_type": "refresh_token"}


def test_signout_revokes_the_token():
    user = auth_response()
    with patch("auth.requests.post", return_value=Response()) as post:
        sign_out(CONFIG, user)
    assert post.call_args.args[0].endswith("/auth/v1/logout")
    assert post.call_args.kwargs["headers"]["Authorization"] == "Bearer access-token"
