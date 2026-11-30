"""Transport and auth settings per stage."""

from __future__ import annotations

import os
from functools import lru_cache
from typing import Literal, Self

from pydantic import model_validator

from sk_ai_mcp_server.config.base import AppSettings, env_file


class Settings(AppSettings):
    transport: Literal["stdio", "streamable-http"] = "stdio"
    host: str = "127.0.0.1"
    port: int = 12300
    public_url: str = "http://127.0.0.1:12300/mcp"
    auth_enabled: bool = True
    auth_issuer: str = ""
    auth_audience: str = ""
    auth_jwks_url: str = ""
    auth_required_scopes: str = "notes:read"

    @model_validator(mode="after")
    def _invariants(self) -> Self:
        if self.is_deployed and self.transport == "streamable-http":
            if not self.auth_enabled:
                raise ValueError(
                    f"an HTTP MCP server in {self.app_env} must verify tokens (AUTH_ENABLED=true)"
                )
            if not (
                self.auth_issuer.startswith("https://")
                and self.auth_jwks_url.startswith("https://")
            ):
                raise ValueError("AUTH_ISSUER and AUTH_JWKS_URL must be https URLs")
            if not self.public_url.startswith("https://"):
                raise ValueError("PUBLIC_URL must be https")
        return self

    @property
    def scopes(self) -> list[str]:
        return [s for s in self.auth_required_scopes.split(",") if s.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings(_env_file=env_file(os.environ.get("APP_ENV", "local")))  # type: ignore[call-arg]
