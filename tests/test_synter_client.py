import httpx
import pytest

from lfx_synter.components.synter.synter_client import (
    MCP_BASE_URL,
    MCP_READONLY_URL,
    SynterMCPError,
    call_synter_tool,
    validate_tool_name,
)


def test_validate_tool_name():
    assert validate_tool_name("list_connected_accounts") == "list_connected_accounts"
    with pytest.raises(SynterMCPError):
        validate_tool_name("../evil")


def test_call_synter_tool_readonly_json():
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        captured["key"] = request.headers.get("x-api-key")
        return httpx.Response(200, json={"jsonrpc": "2.0", "id": "1", "result": {"accounts": []}})

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        res = call_synter_tool("sk_test_123", "list_connected_accounts", {}, read_only=True, client=client)

    assert captured["url"] == MCP_READONLY_URL
    assert captured["key"] == "sk_test_123"
    assert res == {"accounts": []}


def test_call_synter_tool_full_sse():
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        return httpx.Response(
            200,
            headers={"content-type": "text/event-stream"},
            text='event: message\ndata: {"jsonrpc":"2.0","id":"1","result":{"ok":true}}\n\n',
        )

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        res = call_synter_tool("sk_test_123", "get_spend_reconciliation", {"days": 30}, read_only=False, client=client)

    assert captured["url"] == MCP_BASE_URL
    assert res == {"ok": True}


def test_call_synter_tool_401():
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, json={"error": "unauthorized"})

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        with pytest.raises(SynterMCPError, match="401"):
            call_synter_tool("bad", "list_connected_accounts", client=client)
