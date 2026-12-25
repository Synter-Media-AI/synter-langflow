# Synter for Langflow (`lfx-synter`)

Langflow extension bundle connecting Langflow visual flows to **Synter's hosted MCP server** across **30+ ad platforms, GA4, Search Console, PostHog, Mixpanel, and CRMs**.

## Install

```bash
pip install lfx-synter
```

Or install from source:

```bash
pip install git+https://github.com/Synter-Media-AI/synter-langflow.git
```

Requires Langflow 1.13+. Langflow discovers `lfx-synter` automatically via the `langflow.extensions` entry point and adds a **Synter** group to your component sidebar.

## Components

| Component | Purpose | Default Surface |
| --- | --- | --- |
| `SynterAccountsComponent` | List connected ad platforms, analytics, and CRMs | Read-only (`/mcp/directory`) |
| `SynterPerformanceComponent` | Pull spend, conversions, CPA, and ROAS across platforms | Read-only (`/mcp/directory`) |
| `SynterTrackingAuditComponent` | Audit pixel health, CAPI parity, and attribution | Read-only (`/mcp/directory`) |
| `SynterRunToolComponent` | Run any Synter MCP tool with JSON args | Configurable (read-only default) |

## Authentication

Set a Langflow global variable `SYNTER_API_KEY` from [synterai.com/settings/api-keys](https://synterai.com/settings/api-keys) and connect ad accounts at [synterai.com/settings/credentials](https://synterai.com/settings/credentials).

## Links

[Website](https://synterai.com) · [Docs](https://synterai.com/docs/mcp) · [Privacy](https://synterai.com/privacy) · [Terms](https://synterai.com/terms) · [Security](SECURITY.md)
