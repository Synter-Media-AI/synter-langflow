"""Langflow components for Synter paid media and marketing analytics."""

from __future__ import annotations

import json
from typing import Any

from lfx.custom.custom_component.component import Component
from lfx.io import BoolInput, DropdownInput, IntInput, MessageTextInput, Output, SecretStrInput
from lfx.schema.data import Data

from lfx_synter.client import call_synter_tool

PERFORMANCE_TOOL_BY_PLATFORM = {
    "Google Ads": "pull_google_ads_performance",
    "Meta Ads": "pull_meta_ads_performance",
    "LinkedIn Ads": "pull_linkedin_ads_performance",
    "Microsoft Ads": "pull_microsoft_ads_performance",
    "Reddit Ads": "pull_reddit_ads_performance",
    "Apple Ads": "apple_ads_get_performance",
    "Taboola": "taboola_get_performance",
    "Demandbase": "demandbase_get_performance",
    "Impact": "impact_get_performance",
}


class SynterAccountsComponent(Component):
    display_name = "Synter Connected Accounts"
    description = "List all ad platforms, GA4 properties, and CRMs connected in your Synter workspace (read-only)."
    icon = "Megaphone"
    name = "SynterAccounts"

    inputs = [
        SecretStrInput(name="api_key", display_name="Synter API Key", required=True),
    ]
    outputs = [
        Output(display_name="Accounts", name="accounts", method="run"),
    ]

    def run(self) -> Data:
        result = call_synter_tool(self.api_key, "list_connected_accounts", {}, read_only=True)
        return Data(data={"result": result})


class SynterPerformanceComponent(Component):
    display_name = "Synter Ad Performance"
    description = "Pull read-only campaign spend, conversions, CPA, and ROAS from a connected ad platform."
    icon = "Megaphone"
    name = "SynterPerformance"

    inputs = [
        SecretStrInput(name="api_key", display_name="Synter API Key", required=True),
        DropdownInput(
            name="platform",
            display_name="Platform",
            options=list(PERFORMANCE_TOOL_BY_PLATFORM.keys()),
            value="Google Ads",
        ),
        IntInput(name="days", display_name="Lookback Days", value=30),
    ]
    outputs = [
        Output(display_name="Performance", name="performance", method="run"),
    ]

    def run(self) -> Data:
        tool = PERFORMANCE_TOOL_BY_PLATFORM[self.platform]
        result = call_synter_tool(self.api_key, tool, {"days": int(self.days)}, read_only=True)
        return Data(data={"platform": self.platform, "days": int(self.days), "result": result})


class SynterTrackingAuditComponent(Component):
    display_name = "Synter Pixel & Tracking Audit"
    description = "Audit pixel health, server-side CAPI parity, and cross-channel attribution (read-only)."
    icon = "Megaphone"
    name = "SynterTrackingAudit"

    inputs = [
        SecretStrInput(name="api_key", display_name="Synter API Key", required=True),
    ]
    outputs = [
        Output(display_name="Audit", name="audit", method="run"),
    ]

    def run(self) -> Data:
        pixel = call_synter_tool(self.api_key, "get_pixel_health", {}, read_only=True)
        attribution = call_synter_tool(self.api_key, "get_attribution", {}, read_only=True)
        return Data(data={"pixel_health": pixel, "attribution": attribution})


class SynterRunToolComponent(Component):
    display_name = "Synter Run MCP Tool"
    description = "Invoke any Synter MCP tool by name with JSON arguments (defaults to read-only /mcp/directory)."
    icon = "Megaphone"
    name = "SynterRunTool"

    inputs = [
        SecretStrInput(name="api_key", display_name="Synter API Key", required=True),
        MessageTextInput(name="tool_name", display_name="Tool Name", value="get_spend_reconciliation"),
        MessageTextInput(name="arguments_json", display_name="Arguments (JSON)", value="{}"),
        BoolInput(name="read_only", display_name="Read-Only Surface (/mcp/directory)", value=True),
    ]
    outputs = [
        Output(display_name="Result", name="result", method="run"),
    ]

    def run(self) -> Data:
        args: dict[str, Any] = json.loads(self.arguments_json or "{}")
        result = call_synter_tool(self.api_key, self.tool_name, args, read_only=bool(self.read_only))
        return Data(data={"tool": self.tool_name, "result": result})
