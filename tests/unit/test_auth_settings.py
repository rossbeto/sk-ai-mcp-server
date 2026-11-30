from __future__ import annotations

import time

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from pydantic import ValidationError

from sk_ai_mcp_server.auth import JwtTokenVerifier
from sk_ai_mcp_server.config.settings import Settings, get_settings
from sk_ai_mcp_server.store import NotesStore, seeded

pytestmark = pytest.mark.anyio
KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)


def token(**claims: object) -> str:
    base = {
        "iss": "https://id.example.com",
        "aud": "notes-mcp",
        "sub": "u1",
        "scope": "notes:read",
        "exp": int(time.time()) + 60,
    }
    return jwt.encode({**base, **claims}, KEY, algorithm="RS256")


def verifier() -> JwtTokenVerifier:
    return JwtTokenVerifier(
        issuer="https://id.example.com", audience="notes-mcp", key=KEY.public_key()
    )


async def test_a_valid_token() -> None:
    access = await verifier().verify_token(token())
    assert access is not None
    assert access.scopes == ["notes:read"]
    assert access.subject == "u1"


@pytest.mark.parametrize(
    "claims", [{"aud": "other"}, {"iss": "https://evil.example.com"}, {"exp": 1}]
)
async def test_invalid_tokens(claims: dict[str, object]) -> None:
    assert await verifier().verify_token(token(**claims)) is None


def test_store() -> None:
    store = seeded()
    assert [n.title for n in store.search("refund")] == ["Refund policy"]
    with pytest.raises(ValueError, match="empty"):
        NotesStore().add(" ", "")


def test_http_in_a_deployed_stage_needs_auth() -> None:
    with pytest.raises(ValidationError, match="AUTH_ENABLED"):
        Settings(app_env="prod", transport="streamable-http", auth_enabled=False)


@pytest.mark.parametrize("env", ["local", "ci", "stg", "prod"])
def test_profiles_load(monkeypatch: pytest.MonkeyPatch, env: str) -> None:
    monkeypatch.setenv("APP_ENV", env)
    assert get_settings().app_env == env
