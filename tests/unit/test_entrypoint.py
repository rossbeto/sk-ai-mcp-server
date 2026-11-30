"""The entrypoint picks the transport from the settings; logging is JSON with env/service/version."""

from __future__ import annotations

import json
from typing import Any, Literal

import pytest
import structlog

from sk_ai_mcp_server import __main__ as entry
from sk_ai_mcp_server.config.logging import configure_logging
from sk_ai_mcp_server.config.settings import Settings


class FakeServer:
    def __init__(self) -> None:
        self.calls: list[tuple[tuple[Any, ...], dict[str, Any]]] = []

    def run(self, *args: Any, **kwargs: Any) -> None:
        self.calls.append((args, kwargs))


@pytest.mark.parametrize(
    ("transport", "expected"), [("stdio", ("stdio",)), ("streamable-http", ("streamable-http",))]
)
def test_main_runs_the_configured_transport(
    monkeypatch: pytest.MonkeyPatch,
    transport: Literal["stdio", "streamable-http"],
    expected: tuple[str, ...],
) -> None:
    server = FakeServer()
    settings = Settings(app_env="local", transport=transport, _env_file=None)  # type: ignore[call-arg]
    monkeypatch.setattr(entry, "get_settings", lambda: settings)
    monkeypatch.setattr(entry, "build_server", lambda _settings: server)
    entry.main()
    assert server.calls[0][0] == expected
    if transport == "streamable-http":
        assert server.calls[0][1] == {"host": settings.host, "port": settings.port}


@pytest.mark.parametrize("fmt", ["json", "console"])
def test_logging_carries_env_service_version(capsys: pytest.CaptureFixture[str], fmt: str) -> None:
    configure_logging(level="INFO", fmt=fmt, env="ci", service="svc", version="1.0")
    structlog.get_logger().info("hello")
    line = capsys.readouterr().err.strip().splitlines()[-1]
    if fmt == "json":
        record = json.loads(line)
        assert (record["event"], record["env"], record["service"], record["version"]) == (
            "hello",
            "ci",
            "svc",
            "1.0",
        )
    else:
        assert "hello" in line
