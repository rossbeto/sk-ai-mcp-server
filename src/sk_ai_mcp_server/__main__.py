"""``python -m sk_ai_mcp_server``: stdio (default, for desktop clients) or Streamable HTTP (TRANSPORT=streamable-http)."""

from __future__ import annotations

from sk_ai_mcp_server.config.logging import configure_logging
from sk_ai_mcp_server.config.settings import get_settings
from sk_ai_mcp_server.server import build_server


def main() -> None:
    settings = get_settings()
    configure_logging(
        level=settings.log_level,
        fmt="json",
        env=settings.app_env,
        service=settings.service_name,
        version=settings.version,
    )
    server = build_server(settings)
    if settings.transport == "stdio":
        server.run("stdio")
    else:
        server.run("streamable-http", host=settings.host, port=settings.port)


if __name__ == "__main__":
    main()
