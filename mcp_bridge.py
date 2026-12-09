"""Cliente que conecta la aplicación con el servidor MCP por stdio."""
import asyncio
import json
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parent


async def _call(name: str, arguments: dict):
    parameters = StdioServerParameters(
        command=sys.executable,
        args=[str(ROOT / "mcp_server.py")],
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )
    async with stdio_client(parameters) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            response = await session.call_tool(name, arguments)
            structured = getattr(response, "structuredContent", None) or getattr(response, "structured_content", None)
            if structured is not None:
                return structured
            texts = [part.text for part in response.content if getattr(part, "text", None)]
            if len(texts) == 1:
                try:
                    return json.loads(texts[0])
                except json.JSONDecodeError:
                    return texts[0]
            return texts


def call_mcp_tool(name: str, arguments: dict | None = None):
    """Invoca una herramienta por el protocolo MCP, no una llamada directa a la función."""
    return asyncio.run(_call(name, arguments or {}))
