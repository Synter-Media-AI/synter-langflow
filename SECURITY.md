# Security Policy

Please report suspected vulnerabilities privately to [security@synterai.com](mailto:security@synterai.com) (or [joel@synterai.com](mailto:joel@synterai.com)). Do not open a public GitHub issue for a security vulnerability.

Include the affected file, endpoint, or behavior, reproduction steps, and any relevant logs with tokens or credentials removed. We will acknowledge reports promptly and coordinate remediation and disclosure.

## Authentication and credentials

The Synter Antigravity plugin connects to Synter's hosted MCP server (`https://mcp.synterai.com`) using browser-based OAuth 2.1 with PKCE (S256) and Dynamic Client Registration. Never commit access tokens, API keys, advertising-platform credentials, or customer data to this repository.

## Execution surface

This plugin contains no hooks, sidecars, scripts, telemetry, or local executables. All tool execution occurs on Synter's hosted MCP server against accounts explicitly connected and authorized by the user. Spend-affecting writes require explicit user approval; new campaigns are created paused by default.
