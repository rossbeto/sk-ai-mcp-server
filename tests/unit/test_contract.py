"""Contract tests: a real MCP client talks to the server in process (no network, no subprocess)."""

from __future__ import annotations

from typing import Any

import pytest
from mcp import Client

from sk_ai_mcp_server.config.settings import Settings
from sk_ai_mcp_server.server import build_server

pytestmark = pytest.mark.anyio


def server() -> Any:
    return build_server(Settings(app_env="local", transport="stdio"))


async def test_lists_the_tools_resources_and_prompts() -> None:
    async with Client(server()) as client:
        tools = {t.name for t in (await client.list_tools()).tools}
        assert tools == {"search_notes", "add_note"}
        templates = (await client.list_resource_templates()).resource_templates
        assert [t.uri_template for t in templates] == ["note://{note_id}"]
        prompts = {p.name for p in (await client.list_prompts()).prompts}
        assert prompts == {"summarize"}


async def test_search_and_add() -> None:
    async with Client(server()) as client:
        found = await client.call_tool("search_notes", {"query": "refund"})
        assert "Refund policy" in str(found.content)
        added = await client.call_tool(
            "add_note", {"title": "Holidays", "body": "Office closed on 24 Dec."}
        )
        assert not added.is_error
        again = await client.call_tool("search_notes", {"query": "office closed"})
        assert "Holidays" in str(again.content)


async def test_read_a_note_and_get_the_prompt() -> None:
    async with Client(server()) as client:
        resource = await client.read_resource("note://1")
        assert "Refund policy" in str(resource.contents)
        prompt = await client.get_prompt("summarize", {"topic": "refunds"})
        assert "search_notes" in str(prompt.messages)


async def test_bad_input_is_a_tool_error() -> None:
    async with Client(server()) as client:
        result = await client.call_tool("add_note", {"title": " ", "body": "x"})
        assert result.is_error
