"""The MCP server: tools (search, add), a resource template (``note://{note_id}``) and a prompt."""

from __future__ import annotations

from mcp.server.auth.settings import AuthSettings
from mcp.server.mcpserver import MCPServer

from sk_ai_mcp_server.auth import JwtTokenVerifier
from sk_ai_mcp_server.config.settings import Settings
from sk_ai_mcp_server.store import NotesStore, seeded

INSTRUCTIONS = "Notes of the team. Search before adding, and cite note ids in answers."


def build_server(settings: Settings, store: NotesStore | None = None) -> MCPServer:
    notes = store or seeded()
    http_auth = settings.transport == "streamable-http" and settings.auth_enabled
    server = MCPServer(
        name="sk-ai-mcp-server",
        instructions=INSTRUCTIONS,
        version=settings.version,
        token_verifier=JwtTokenVerifier(
            issuer=settings.auth_issuer,
            audience=settings.auth_audience,
            jwks_url=settings.auth_jwks_url,
        )
        if http_auth
        else None,
        auth=AuthSettings(
            issuer_url=settings.auth_issuer,  # type: ignore[arg-type]
            resource_server_url=settings.public_url,  # type: ignore[arg-type]
            required_scopes=settings.scopes,
        )
        if http_auth
        else None,
    )

    @server.tool(
        description="Search the notes; every word must appear. Returns id, title and the start of the body."
    )
    def search_notes(query: str, limit: int = 5) -> list[dict[str, object]]:
        return [
            {"id": n.id, "title": n.title, "snippet": n.body[:200]}
            for n in notes.search(query, min(limit, 20))
        ]

    @server.tool(description="Add a note. Returns the new note's id.")
    def add_note(title: str, body: str, tags: list[str] | None = None) -> dict[str, object]:
        note = notes.add(title, body, tuple(tags or ()))
        return {"id": note.id, "title": note.title}

    @server.resource(
        "note://{note_id}", mime_type="text/markdown", description="One note as Markdown"
    )
    def note(note_id: str) -> str:
        found = notes.get(int(note_id))
        if found is None:
            raise ValueError(f"note {note_id} does not exist")
        return f"# {found.title}\n\n{found.body}\n"

    @server.prompt(description="Summarise the notes that match a topic, citing their ids")
    def summarize(topic: str) -> str:
        return f"Search the notes for '{topic}' with search_notes, read the relevant ones, and summarise them, citing note ids."

    return server
