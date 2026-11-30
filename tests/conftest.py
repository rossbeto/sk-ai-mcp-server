from __future__ import annotations

import os
from pathlib import Path

import pytest

os.environ.setdefault("APP_CONFIG_DIR", str(Path(__file__).resolve().parents[1] / "config"))

from sk_ai_mcp_server.config.settings import get_settings


@pytest.fixture(autouse=True)
def _fresh_settings() -> None:
    get_settings.cache_clear()


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"
