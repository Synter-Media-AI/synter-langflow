"""Streamable HTTP MCP JSON-RPC client for Synter Langflow components."""

from __future__ import annotations

import json
import re
import uuid
from typing import Any

import httpx

MCP_BASE_URL = "https://mcp.synterai.com"
MCP_READONLY_URL = "https://mcp.synterai.com/mcp/directory"
DEFAULT_TIMEOUT_SECONDS = 120.0
USER_AGENT = "langflow-synter-bundle/1.0.0"

_TOOL_NAME_RE = re.compile(r"^[a-z][a-z0-9_]{1,80}$")


class SynterMCPError(Exception):
    """Raised when a Synter MCP request fails cleanly."""


def unwrap_secret(value: Any) -> str:
    if hasattr(value, "get_secret_value"):
        value = value.get_secret_value()
    return str(value or "").strip()


def validate_tool_name(name: str) -> str:
    cleaned = (name or "").strip()
    if not _TOOL_NAME_RE.match(cleaned):
        raise SynterMCPError(f"Invalid Synter tool name: {cleaned!r}")
    return cleaned


def _parse_mcp_response(resp: httpx.Response) -> dict[str, Any]:
    ctype = (resp.headers.get("content-type") or "").lower()
    if "text/event-stream" in ctype:
        last_data = None
        for line in resp.text.splitlines():
            if line.startswith("data:"):
                payload = line[5:].strip()
                if payload:
                    last_data = json.loads(payload)
        if last_data is None:
            raise SynterMCPError("Empty SSE response from Synter MCP server")
        return last_data
    return resp.json()


def call_synter_tool(
    api_key: str,
    tool_name: str,
    arguments: dict[str, Any] | None = None,
    *,
    read_only: bool = True,
    timeout: float = DEFAULT_TIMEOUT_SECONDS,
    client: httpx.Client | None = None,
) -> dict[str, Any]:
    """Execute a Synter MCP tool via Streamable HTTP JSON-RPC (`tools/call`)."""
    key = unwrap_secret(api_key)
    if not key:
        raise SynterMCPError(
            "Missing Synter API key. Create one in Synter Settings > API Keys (https://synterai.com/settings/api-keys)."
        )
    tool = validate_tool_name(tool_name)
    url = MCP_READONLY_URL if read_only else MCP_BASE_URL
    headers = {
        "x-api-key": key,
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "User-Agent": USER_AGENT,
    }
    body = {
        "jsonrpc": "2.0",
        "id": str(uuid.uuid4()),
        "method": "tools/call",
        "params": {
            "name": tool,
            "arguments": arguments or {},
        },
    }
    owns_client = client is None
    http = client or httpx.Client(timeout=timeout)
    try:
        resp = http.post(url, headers=headers, json=body)
    finally:
        if owns_client:
            http.close()

    if resp.status_code == 401:
        raise SynterMCPError("Synter rejected the API key (401). Check SYNTER_API_KEY.")
    if resp.status_code == 429:
        raise SynterMCPError("Rate limit reached (429); retry shortly.")
    if resp.status_code >= 400:
        raise SynterMCPError(f"Synter MCP returned HTTP {resp.status_code}: {resp.text[:400]}")

    envelope = _parse_mcp_response(resp)
    if "error" in envelope and envelope["error"]:
        err = envelope["error"]
        msg = err.get("message") if isinstance(err, dict) else str(err)
        raise SynterMCPError(f"Synter MCP error: {msg}")
    return envelope.get("result", envelope)
