"""Bearer tokens for the HTTP transport: JWTs from your identity provider, checked against its JWKS.

The server is an OAuth **resource server**: it verifies tokens, it does not issue them. Issuer, audience, the
JWKS URL and the required scopes come from the stage's settings.
"""

from __future__ import annotations

from typing import Any

import jwt
from mcp.server.auth.provider import AccessToken


class JwtTokenVerifier:
    def __init__(self, *, issuer: str, audience: str, jwks_url: str = "", key: Any = None) -> None:
        self.issuer, self.audience = issuer, audience
        self._jwks = jwt.PyJWKClient(jwks_url) if jwks_url else None
        self._key = key  # tests pass a public key instead of a JWKS URL

    async def verify_token(self, token: str) -> AccessToken | None:
        try:
            key = (
                self._key if self._jwks is None else self._jwks.get_signing_key_from_jwt(token).key
            )
            claims: dict[str, Any] = jwt.decode(
                token,
                key,
                algorithms=["RS256", "ES256"],
                audience=self.audience,
                issuer=self.issuer,
            )
        except jwt.PyJWTError:
            return None
        scopes = str(claims.get("scope", "")).split()
        return AccessToken(
            token=token,
            client_id=str(claims.get("azp") or claims.get("client_id") or claims.get("sub", "")),
            scopes=scopes,
            expires_at=claims.get("exp"),
            resource=self.audience,
            subject=claims.get("sub"),
            claims=claims,
        )
