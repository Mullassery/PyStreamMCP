# PyStreamMCP

<!-- badges:start -->
[![PyPI Version](https://img.shields.io/pypi/v/PyStreamMCP?logo=pypi&logoColor=white)](https://pypi.org/project/PyStreamMCP/)
[![PyPI Downloads](https://img.shields.io/pypi/dm/PyStreamMCP?label=downloads%2Fmonth&logo=pypi&logoColor=white)](https://pypistats.org/packages/pystreammcp)
[![Python Versions](https://img.shields.io/pypi/pyversions/PyStreamMCP?logo=python&logoColor=white)](https://pypi.org/project/PyStreamMCP/)
[![License](https://img.shields.io/github/license/Mullassery/PyStreamMCP)](https://github.com/Mullassery/PyStreamMCP/blob/main/LICENSE)

[![CI](https://github.com/Mullassery/PyStreamMCP/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Mullassery/PyStreamMCP/actions/workflows/ci.yml)

[![GitHub Stars](https://img.shields.io/github/stars/Mullassery/PyStreamMCP?style=social)](https://github.com/Mullassery/PyStreamMCP/stargazers)
[![GitHub Forks](https://img.shields.io/github/forks/Mullassery/PyStreamMCP?style=social)](https://github.com/Mullassery/PyStreamMCP/forks)
[![Last Commit](https://img.shields.io/github/last-commit/Mullassery/PyStreamMCP)](https://github.com/Mullassery/PyStreamMCP/commits/main)
[![Open Issues](https://img.shields.io/github/issues/Mullassery/PyStreamMCP)](https://github.com/Mullassery/PyStreamMCP/issues)
<!-- badges:end -->

Context and token optimization for AI agents — query planning, source discovery, and MCP orchestration.

## What it is

PyStreamMCP is an AI-agent intelligence layer: query planning, context discovery, and
token-cost optimization, exposed both as a Python SDK and as an MCP (Model Context
Protocol) tool server. It also includes a small event-driven orchestration/federation
layer for coordinating multiple MCP endpoints. The published package is **pure Python** —
`pip install` works with no Rust toolchain or compiler.

## Features / Highlights

- **Agent query planning** — `pystreammcp.Agent` with selectable optimization strategies
  (`token_efficient`, `balanced`, `quality_first`) and token accounting.
- **Source discovery** — `SourceRegistry` ranks registered data sources by real
  word-overlap relevance (Jaccard) to a query; backs REST `/discover`, the
  `pystreammcp_discover` MCP tool, and `LangchainAdapter.discover()`.
- **MCP tool server** — `PyStreamMCPHandler` wires the MCP tool-call surface directly to a
  live `Orchestrator`/`EventRouter`; MCP tool args are validated with Pydantic and the
  advertised schema is generated from the same models.
- **MCP orchestration & federation** — `Orchestrator` probes each configured endpoint's
  real `tools/list` MCP method, with lexical tool-relevance ranking and capability
  matching.
- **Webhook event server** — `pystreammcp.server.create_flask_app()` exposes an
  HMAC-SHA256-signed event endpoint; unsigned or invalid events are rejected, and the
  endpoint fails closed (`503`) if no secret is configured.
- **Framework adapters** — real-tested LangChain, LlamaIndex, and Semantic Kernel
  adapters under `pystreammcp.integrations`.
- **CLI** — `pystreammcp` with `query` / `server` / `version` / `dashboard`.
- **OKF integration** — an Open Knowledge Format catalog/discovery/query-planner feature
  (see [`OKF_INTEGRATION.md`](OKF_INTEGRATION.md)).

## Who it's for / Use cases

- **Giving an AI agent a query-planning layer over multiple data sources**, exposed as
  real MCP tools rather than hand-rolled per-agent glue code.
- **Coordinating multiple MCP endpoints** through the event-driven
  orchestration/federation layer instead of wiring each one separately.
- **Tracking token-cost optimization** across agent queries.
- **Adding MCP support to an existing agent framework** through the shipped adapters.

## What it is not

- **The Rust backend is not shipped.** `core/` and `python/src/lib.rs` are an in-progress
  Rust workspace intended as a future performance backend; the wheel built from
  `pyproject.toml` is pure Python. The workspace compiles and its tests pass, but it is
  tracked separately and not part of the published package.
- **Federated joins need the optional backend.** With `pystreammcp[federation]` and
  registered sources they run on DuckDB (see below). Without it they report
  `"status": "not_implemented"` rather than fabricated result rows.
- **The prompt classifier is rule-based.** `PromptClassifier.train()` reports
  `"not_trainable"`; it learns nothing and has no accuracy figure.
- **Source discovery is a word-overlap heuristic, not semantic search.**
  `SourceRegistry` uses Jaccard token overlap; wrap it with your own similarity scoring if
  you need embeddings.
- **Some framework names in the code are experimental helpers, not integrations.**
  `crewai`, `pydantic_ai`, `haystack`, `temporal`, and `airflow` modules exist under
  `pystreammcp.integrations`/`pystreammcp.orchestration`, but they never import those
  vendor SDKs and are not supported. See
  [Experimental / unsupported integrations](#experimental--unsupported-integrations).
- **Optional concurrency/framework packages have Python constraints.** The core SDK
  (`Agent`, `SourceRegistry`, `Orchestrator`) supports Python 3.9+, but the `mcp` and
  `semantic-kernel` extras require Python 3.10+ (their upstream packages don't publish
  3.9-compatible releases). CI tests 3.10, 3.11, and 3.12 only.
- **Known dependency CVE.** `pillow`, which `llama-index` installs, has one known
  vulnerability without a fixed version (CVE-2026-137940, checked 2026-12-27). It only
  concerns the `llamaindex` extra.
- **The HTTP servers have no auth layer of their own.** They bind to `127.0.0.1`
  (localhost-only) by default; pass `host="0.0.0.0"` explicitly only inside a network
  boundary you control. The event endpoint requires HMAC-SHA256 signatures. See
  [SECURITY.md](SECURITY.md).

## Project status

**Beta.** Current version **3.4.0** (`Development Status :: 4 - Beta`). The pure-Python
package is the shipped artifact and is under active hardening; the Rust workspace compiles
and passes its tests but is not shipped. CI runs `ruff`, the Python tests and the Rust tests
on every pull request. See
[`docs/internal/ROADMAP_HONEST.md`](docs/internal/ROADMAP_HONEST.md) for the unhedged status.

## What is tested

**Well**: automated tests run the real code, including failures, against the real database or service it needs. **Partly**: only some paths are tested, or a local stand-in replaces the outside service. **No**: no automated test runs it. Try anything not marked **Well** with your own setup before you rely on it.

| Area | Tested | How | Not tested |
|---|---|---|---|
| Tool server, sign-in, discovery | **Well** | Python tests | No known gap |
| Combining sources with DuckDB | **Well** | Python tests with a real DuckDB | Large data |
| Webhook server | **Well** | Python tests, including wrong signatures | Heavy use |
| LangChain, LlamaIndex, Semantic Kernel | **Partly** | The real libraries, without a model | A real agent |
| Airflow, Temporal, CrewAI, Haystack, no-code | **Partly** | Mostly stand-ins | The real services |
| Rust version | **Partly** | Its own Rust tests | It is not part of the package |
| `multi_agent`, `streaming`, `cli_daemon` | **No** | No test | Not connected: call it yourself |

Last checked: 2026-12-23.

## Installation

```bash
pip install PyStreamMCP
```

Optional extras — install only what you need:

```bash
pip install "PyStreamMCP[api]"              # FastAPI + Flask HTTP servers
pip install "PyStreamMCP[mcp]"              # MCP protocol client library
pip install "PyStreamMCP[langchain]"        # LangChain adapter
pip install "PyStreamMCP[llamaindex]"       # LlamaIndex adapter
pip install "PyStreamMCP[semantic-kernel]"  # Semantic Kernel adapter
pip install "PyStreamMCP[all-integrations]" # all supported framework adapters
```

`all-integrations` installs only the supported/tested adapters (LangChain,
LlamaIndex, Semantic Kernel). There are no extras for experimental modules.

Requires Python 3.9+ for the core SDK; the `mcp` and `semantic-kernel` extras require
Python 3.10+.

## Experimental / unsupported integrations

These modules are **not supported**, have no optional extra, and are not tested
against the real vendor SDKs:

- `pystreammcp.integrations.crewai`
- `pystreammcp.integrations.pydantic_ai`
- `pystreammcp.integrations.haystack`
- `pystreammcp.orchestration.temporal`
- `pystreammcp.orchestration.airflow`

They are in-process PyStreamMCP helpers only: they never import the vendor
package. Constructing them raises `ExperimentalIntegrationError` unless you
explicitly opt in with `experimental=True` or
`PYSTREAMMCP_ENABLE_EXPERIMENTAL=1`. `TemporalClient` is not a Temporal client
and the Airflow operators are not `BaseOperator` subclasses. See
[docs/INTEGRATIONS.md](docs/INTEGRATIONS.md) for the tested support matrix.

## Quick start

```python
from pystreammcp import Agent

agent = Agent(
    agent_id="recommendation_engine",
    name="Product Recommendation Engine",
    optimization_strategy="token_efficient",  # or "balanced" / "quality_first"
    max_tokens=1000,
)

result = agent.query("What are the top 10 customers by lifetime value?")

print(f"Baseline tokens:  {result.baseline_tokens}")
print(f"Optimized tokens: {result.optimized_tokens}")
print(f"Reduction:        {result.cost_reduction_percent:.1f}%")
```

Token counts are estimated from the actual query text (a ~4-characters-per-token
heuristic) and the reduction is computed from the selected strategy — not a fixed number.
See [`examples/basic_usage.py`](examples/basic_usage.py) for a full walkthrough.

## HTTP authentication

Every non-health HTTP route now enforces authentication:

- Set `PYSTREAMMCP_API_KEY` and send `X-API-Key` or `Authorization: Bearer`.
- If unset, only loopback clients are accepted; a network-exposed server fails
  closed rather than serving queries/sources anonymously.
- `/health` stays open for probes.

This applies to both the Flask and FastAPI server factories. The MCP tool
transport is separate and should be placed behind your MCP host's auth.

## Changelog

### 3.3.4
- Added API-key/Bearer auth to both Flask/FastAPI factories.
- Added token enforcement to MCP `call_tool`.
- Added DuckDB/SQLGlot federation (`pystreammcp[federation]`).

## Federated execution (DuckDB + SQLGlot)

Cross-source joins are no longer only a `not_implemented` response. Install
the optional backend and register sources:

```bash
pip install "pystreammcp[federation]"
```

```python
from pystreammcp import FederatedQueryEngine

with FederatedQueryEngine() as engine:
    engine.register_sqlite("crm", "crm.db")
    engine.register_parquet("warehouse", "orders.parquet")
    result = engine.execute_join(
        "crm.customers", "warehouse.orders", "l.id = r.customer_id",
        columns="l.id, l.name, r.total",
    )
print(result.columns, result.rows[:5])
```

Supported sources: SQLite, Parquet and CSV. Queries are read-only, bounded by
a row limit, and dialect SQL is transpiled with SQLGlot. An MCP handler created
with `PyStreamMCPHandler(orchestrator, federation_engine=engine)` uses this
path for `handle_cross_database_join`; otherwise the original honest
`not_implemented` behavior remains.

## Usage

**Data source discovery:**

```python
from pystreammcp import SourceRegistry

registry = SourceRegistry()
registry.register(
    "orders_db",
    description="customer order history and revenue by quarter",
    type="database",
    tags=["orders", "revenue"],
)

results = registry.discover("customer revenue by quarter")
# [{"name": "orders_db", "type": "database", "relevance": 0.4444, "matched_terms": [...]}]
```

**MCP orchestration & federation** (`pystreammcp.toml`):

```toml
[federation]
endpoints = [
    "http://localhost:8765/mcp",
    "http://localhost:8766/mcp",
]
```

```python
from pystreammcp import Orchestrator

orch = Orchestrator()  # reads ./pystreammcp.toml
result = orch.discover_mcp_projects()
```

**Webhook event server (HMAC-SHA256):**

```bash
export PYSTREAMMCP_WEBHOOK_SECRET="a long random shared secret"
```

Senders compute `HMAC-SHA256(secret, raw_request_body)` and send it as
`X-PyStreamMCP-Signature: sha256=<hex digest>`. Requests with a missing or invalid
signature are rejected with `401`; with no secret configured, the endpoint rejects every
request with `503`.

**Testing:**

```bash
pip install -e ".[dev,api,mcp,langchain,llamaindex,semantic-kernel]"
pytest tests/ -v
```

`tests/test_support_matrix.py` asserts that this documented matrix, the extras in
`pyproject.toml`, and the runtime guards stay in sync.

```bash
pytest tests/test_support_matrix.py -v
```

## Documentation

- [Documentation index](docs/README.md)
- [Cross-repo integrations](docs/INTEGRATIONS.md) — wired / real-tested / not tested
- [`docs/internal/ROADMAP_HONEST.md`](docs/internal/ROADMAP_HONEST.md) — full, unhedged status: what's tested, what's fabricated/broken, technical debt, what's explicitly not built
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — how the shipped package is structured, with a diagram
- [`OKF_INTEGRATION.md`](OKF_INTEGRATION.md) — the OKF catalog/discovery/query-planner feature
- [`CHANGELOG.md`](CHANGELOG.md) — release history
- [`examples/`](examples/) — runnable examples, including framework integrations and the MCP orchestrator

## Known issues and deferred work

**Blocked / failed:**
- Semantic retrieval/Graphify integration and MCP hardening.

**Rejected / deferred:**
- The Rust backend; not shipped.

Full shipped/blocked/rejected detail: [`docs/internal/QUEUE_STATUS.md`](docs/internal/QUEUE_STATUS.md).

## Contributing

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) and
[CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). Report security issues per
[SECURITY.md](SECURITY.md).

## Part of LLM Tooling & Intelligence

PyStreamMCP is one of ten tools in the [LLM Tooling & Intelligence](https://github.com/Mullassery#llm-tooling--intelligence) family. Each tool runs on its own and owns one job. Shared contracts between them are being added; this section says plainly which connections exist today and which are planned.

| Layer | Repo | Owns |
|---|---|---|
| Core infrastructure | [PyTokenCalc](https://github.com/Mullassery/PyTokenCalc) | Token counts, the price list, usage reconciliation |
|  | [PyInferenceManager](https://github.com/Mullassery/PyInferenceManager) | Routing model calls across hosted and local providers |
|  | [OpenAnchor](https://github.com/Mullassery/OpenAnchor) | Attributing token usage and cost inside your app |
|  | [PyStreamAI](https://github.com/Mullassery/PyStreamAI) | Serving and deploying your own models |
| Context engineering | [PyContextFold](https://github.com/Mullassery/PyContextFold) | Folding content to fit a token budget, with loss labels |
|  | **PyStreamMCP** (this repo) | Query planning and source discovery for agents |
|  | [PyStreamPDF](https://github.com/Mullassery/PyStreamPDF) | Turning PDFs into token-budgeted chunks |
| RAG intelligence | [PyVectorHound](https://github.com/Mullassery/PyVectorHound) | Why retrieval is weak |
| Agent observability | [PyAgentHound](https://github.com/Mullassery/PyAgentHound) | Why an agent run failed |
| Applied AI | [PyInterviewBot](https://github.com/Mullassery/PyInterviewBot) | Voice AI interviews on local models |

### What this repo owns

**Owns**

- Deciding which sources an agent should query: query planning and source discovery
- Fetching from several endpoints and returning what it found
- MCP tools for agents to do this

**Does not own** (and who does)

- Compressing what it fetched: [PyContextFold](https://github.com/Mullassery/PyContextFold)
- Parsing PDFs: [PyStreamPDF](https://github.com/Mullassery/PyStreamPDF)
- Calling models: [PyInferenceManager](https://github.com/Mullassery/PyInferenceManager)
- Crawling the web: [MudFish](https://github.com/Mullassery/MudFish)

**Overlaps still in the code** (to be handed to the owner)

- Its "context optimization" features: compression belongs to [PyContextFold](https://github.com/Mullassery/PyContextFold); PyStreamMCP keeps choosing and fetching sources

Where this repo's code still overlaps another tool's job, the owner's version is the reference and this repo will delegate to it.

### Works with today

- [PyStreamPDF](https://github.com/Mullassery/PyStreamPDF)'s Excel export optionally calls PyStreamMCP's quality validator.
- [PyContextFold](https://github.com/Mullassery/PyContextFold) has an optional benchmark adapter.

### Planned family integrations

- Produce `context-chunk.v1` records for the sources it finds, so [PyVectorHound](https://github.com/Mullassery/PyVectorHound) can evaluate them.

### Privacy, PII and consent

- Caches source results with a TTL. No PII scanning was found.
- Planned: scan cached results with [PyPrivacyCore](https://github.com/Mullassery/PyPrivacyCore)'s PII detection and add a [PyDSR](https://github.com/Mullassery/PyDSR) connector for the cache.
- The family's privacy plumbing is planned to use [PyConsent](https://github.com/Mullassery/PyConsent) (consent decisions), [PyPrivacyCore](https://github.com/Mullassery/PyPrivacyCore) (PII detection and redaction, records of processing, retention, DPIA screening) and [PyDSR](https://github.com/Mullassery/PyDSR) (access and erasure requests), shared with the MarTech tools.

### Other related projects

- [PyStreamXL](https://github.com/Mullassery/PyStreamXL) — stream large Excel workbooks with constant memory

[Browse all projects →](https://github.com/Mullassery)

## License

This project is licensed under the [Apache License 2.0](LICENSE).
