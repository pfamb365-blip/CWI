"""Supabase email/password authentication using the free Auth REST API."""
from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Mapping
from urllib.parse import urlparse

import requests


class SupabaseError(RuntimeError):
    """A safe, user-facing authentication or database error."""


@dataclass(frozen=True)
class SupabaseConfig:
    url: str
    anon_key: str

    def __post_init__(self) -> None:
        parsed = urlparse(self.url)
        if parsed.scheme not in {"https", "http"} or not parsed.netloc:
            raise SupabaseError("SUPABASE_URL must be a valid Supabase project URL.")
        if parsed.scheme != "https" and parsed.hostname not in {"localhost", "127.0.0.1", "::1"}:
            raise SupabaseError("SUPABASE_URL must use HTTPS.")
        if (not self.anon_key or "service_role" in self.anon_key.casefold()
                or self.anon_key.startswith("sb_secret_")):
            raise SupabaseError("Use the Supabase anon/publishable key, never a service-role or secret key.")
        object.__setattr__(self, "url", self.url.rstrip("/"))


def config_from_secrets(secrets: Mapping) -> SupabaseConfig | None:
    """Read Supabase credentials only from Streamlit secrets, never from .env."""
    try:
        url = str(secrets["SUPABASE_URL"]).strip()
    except (KeyError, FileNotFoundError):
        url = ""
    try:
        anon_key = str(secrets["SUPABASE_ANON_KEY"]).strip()
    except (KeyError, FileNotFoundError):
        anon_key = ""
    if not url and not anon_key:
        return None
    if not url or not anon_key:
        raise SupabaseError("Set both SUPABASE_URL and SUPABASE_ANON_KEY in Streamlit secrets.")
    return SupabaseConfig(url, anon_key)


def _request(config: SupabaseConfig, path: str, payload: dict,
             access_token: str | None = None, params: dict | None = None) -> dict:
    headers = {"apikey": config.anon_key, "Content-Type": "application/json"}
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"
    try:
        response = requests.post(
            f"{config.url}/auth/v1/{path}",
            json=payload,
            params=params,
            headers=headers,
            timeout=15,
        )
    except requests.RequestException as error:
        raise SupabaseError("Could not connect to Supabase. Check your connection and try again.") from error
    try:
        data = response.json()
    except ValueError:
        data = {}
    if response.status_code >= 400:
        detail = data.get("msg") or data.get("message") or data.get("error_description")
        if not detail:
            detail = "Supabase could not complete the request."
        raise SupabaseError(str(detail))
    if not isinstance(data, dict):
        raise SupabaseError("Supabase returned an unexpected authentication response.")
    return data


def _session_from_response(data: dict) -> dict:
    user = data.get("user") or {}
    access_token = data.get("access_token")
    if not user.get("id") or not access_token:
        raise SupabaseError("Supabase did not return a signed-in session.")
    return {
        "user_id": str(user["id"]),
        "email": str(user.get("email") or ""),
        "access_token": str(access_token),
        "refresh_token": str(data.get("refresh_token") or ""),
        "expires_at": time.time() + int(data.get("expires_in") or 3600),
    }


def sign_up(config: SupabaseConfig, email: str, password: str) -> dict | None:
    email = email.strip()
    if not email or not password:
        raise SupabaseError("Enter an email address and password.")
    data = _request(config, "signup", {"email": email, "password": password})
    if not data.get("access_token"):
        return None
    return _session_from_response(data)


def sign_in(config: SupabaseConfig, email: str, password: str) -> dict:
    email = email.strip()
    if not email or not password:
        raise SupabaseError("Enter an email address and password.")
    data = _request(config, "token", {"email": email, "password": password},
                    params={"grant_type": "password"})
    return _session_from_response(data)


def access_token(config: SupabaseConfig, user: dict) -> str:
    """Refresh a short-lived access token before it expires."""
    token = user.get("access_token", "")
    if token and float(user.get("expires_at", 0)) > time.time() + 60:
        return token
    refresh_token = user.get("refresh_token", "")
    if not refresh_token:
        raise SupabaseError("Your sign-in expired. Please log in again.")
    data = _request(config, "token", {"refresh_token": refresh_token},
                    params={"grant_type": "refresh_token"})
    refreshed = _session_from_response(data)
    if refreshed["user_id"] != str(user.get("user_id")):
        raise SupabaseError("Supabase returned a different account during token refresh.")
    user.update(refreshed)
    return refreshed["access_token"]


def sign_out(config: SupabaseConfig, user: dict) -> None:
    token = user.get("access_token")
    if not token:
        return
    headers = {"apikey": config.anon_key, "Authorization": f"Bearer {token}"}
    try:
        response = requests.post(f"{config.url}/auth/v1/logout", headers=headers, timeout=15)
    except requests.RequestException as error:
        raise SupabaseError("Could not contact Supabase to end the session.") from error
    if response.status_code >= 400:
        raise SupabaseError("Supabase could not revoke the session. You have been logged out here.")
