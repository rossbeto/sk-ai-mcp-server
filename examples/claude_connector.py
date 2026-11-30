"""Claude calling this server through the Messages API MCP connector (needs a public HTTPS URL and a key).

    MCP_URL=https://mcp.example.com/mcp MCP_TOKEN=... uv run python examples/claude_connector.py

Not part of make ci (it spends tokens and needs a reachable server).
"""

import os

import anthropic

client = anthropic.Anthropic()
response = client.beta.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    betas=["mcp-client-2025-11-20"],
    mcp_servers=[
        {"type": "url", "url": os.environ["MCP_URL"], "name": "notes", "authorization_token": os.environ.get("MCP_TOKEN")}
    ],
    tools=[{"type": "mcp_toolset", "mcp_server_name": "notes"}],
    messages=[{"role": "user", "content": "What is our refund policy? Cite the note."}],
)
print("".join(block.text for block in response.content if block.type == "text"))
