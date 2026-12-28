# Resana Shared AI Architecture

> **Deprecated.** The old cross-product gateway instructions at this address have been retired. Current Tajrobe behavior is defined by the [product registration](../../deploy/resana/product.yaml), [agent permissions](../agent-actions.md) and the service code linked below. This page keeps earlier issue links usable.

[Setup](../getting-started.md) · [Interactive guide](../explore.html) · [API and tool reference](../../apps/web/public/reference/index.html)

<a id="1-principles"></a>
<a id="2-request-path"></a>
<a id="hop-by-hop-breakdown"></a>
<a id="3-what-is-shared-vs-per-service"></a>

## How a request travels

The web app signs the person in through Core. Tajrobe checks the person's access to the record and which action they requested. For model-backed work, its API uses an authenticated Core service client. Core manages model selection, provider credentials and usage limits. Opening the assistant is a separate action from submitting a task.

[Tajrobe’s text client](../../apps/api/src/tajrobe_api/ai/__init__.py) masks supported identifiers and requests a completion from Core. The [service client](../../apps/api/src/tajrobe_api/services/core_client.py) sends a Core file ID for transcription. The product’s [MCP server](../../apps/api/src/tajrobe_api/mcp/server.py) exposes authorized tools.

<a id="4-client-conventions-every-service-must-follow"></a>
<a id="5-environment-variables-every-service"></a>

## What to configure

Use the public Core issuer, its API address as reachable from the service and the registered `tajrobe-api` client. Keep the client secret on the server. The website uses its own public client and registered callback. Never put model credentials in the browser, checkout or product configuration.

| Operation | Core path |
|---|---|
| Text | `/platform/v1/ai/openai/v1/chat/completions` |
| Audio transcription | `/platform/v1/ai/audio/transcriptions` |

<a id="6-per-service-ai-capabilities-catalog"></a>
<a id="7-decision-log-open"></a>
<a id="8-anti-patterns-to-watch-for-in-each-service"></a>

## What a successful response means

A [mentor match](../../apps/api/src/tajrobe_api/services/match_engine.py) can appear without an explanation. A [draft](../../apps/api/src/tajrobe_api/services/session_service.py) can fail independently of a booking. Check the appointment status before retrying a reservation. A tool that returns `pending_approval` still needs a human decision.

<a id="9-what-this-document-is-not"></a>
<a id="10-references"></a>

## Further checks

See [running the product](build-and-run-guide.md), [offline prompt scoring](build-and-run-guide.md#prompt-benchmarks) and [external Core](../external-core.md). Use separate, authorized tests for live model quality, access controls and external delivery. A visible tool description establishes none of these outcomes on its own.
