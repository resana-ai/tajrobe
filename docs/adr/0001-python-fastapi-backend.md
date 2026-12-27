# ADR 0001: Python FastAPI Backend Architecture

- **Status**: Accepted
- **Date**: 2026-10-15
- **Deciders**: Resana Platform Engineering, Tajrobe Core Team

---

## 1. Context

Tajrobe is a mentorship marketplace facilitating 1-on-1 consultations, asynchronous Q&A, and group office hours. Key architectural requirements include:
1. High-concurrency asynchronous I/O for handling reservation holds, calendar availability computations, and real-time webhook events.
2. Native support for Model Context Protocol (MCP) Streamable HTTP / Server-Sent Events (SSE) for AI agent integration.
3. Strict schema validation, RFC 9457 Problem Details error generation, and OpenAPI 3.1 contract compliance.
4. Seamless integration with Persian NLP, ASR transcription pipelines, and Iranian temporal engines.

## 2. Decision

We adopt **Python (3.12+) with FastAPI** as the core backend framework for `tajrobe-api`.
- **Framework**: FastAPI with Pydantic v2 for high-throughput async endpoint execution and runtime validation.
- **ASGI Server**: Uvicorn with standard uvloop event loop.
- **ORM & Database**: SQLAlchemy 2.0 (asyncio) with `asyncpg` for PostgreSQL 18.
- **MCP Host**: Direct mounting of `mcp.server.mcpserver` over Starlette SSE on `/mcp`.
- **Package Management**: `uv` for sub-second deterministic workspace dependency resolution.

## 3. Consequences

### Positive
- High-performance asynchronous execution for I/O-bound operations (Valkey holds, PostgreSQL queries, Core Platform API calls).
- Automatic generation of OpenAPI 3.1 specification, enabling contract testing with Schemathesis.
- Single unified language ecosystem for backend business logic, MCP agent tools, and AI prompt evaluation harnesses.
- Built-in type safety with Python type annotations and Pydantic validation.

### Negative & Mitigations
- GIL limitations for CPU-heavy tasks: mitigated by delegating video processing and heavy AI inference to Resana Core Platform microservices.
- Startup initialization overhead: mitigated by async connection pooling and lightweight container images.

## 4. Compliance

- Conforms to **Engineering Handbook §3 (Stack & Versions)** and **§6.1 (FastAPI Conventions)**.
- Conforms to **Spec §4 (Independent Product Architecture)**.
