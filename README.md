# GeminiMarketingEvolution OS

**Self-Improving Agentic Advertising, Causal Marketing Intelligence and Campaign Optimization Platform**

![Platform overview](docs/graphics/architecture.svg)

Independent Google Marketing Platform / Google Cloud-inspired engineering reference. Not affiliated with or endorsed by Google. Demonstrates bounded advertising strategy evolution, synthetic geo experiments, causal evaluation, Google SDK adapters and governed release control. No live advertising activation, production certification, real incremental lift or autonomous code/weight rewriting is claimed.

[![CI](../../actions/workflows/ci.yml/badge.svg)](../../actions/workflows/ci.yml) · Python 3.11+ · Gemini SDK · ADK · Meridian bridge · BigQuery · FastAPI · MCP

## Executive summary

Marketing platforms optimize campaigns, but the intelligence used to propose and evaluate strategies also needs rigorous evaluation. GeminiMarketingEvolution explores a reusable campaign-policy improvement layer: propose bounded cross-channel budgets, evaluate on independent synthetic market clusters, preserve evidence, and promote only a passing configuration after explicit operator review.

The independent project uses publicly documented Google APIs rather than proprietary Ask Advisor, Smart Bidding or Performance Max internals. Google Meridian offers a separate Bayesian marketing mix modeling framework; this repository includes an SDK bridge, not a fitted Meridian model. See [Google Ads API](https://developers.google.com/google-ads/api/docs/start), [Meridian](https://developers.google.com/meridian), [Google GenAI SDK](https://googleapis.github.io/python-genai/) and [ADK](https://google.github.io/adk-docs/).

## Contents

- [Capabilities](#capabilities)
- [Architecture and system design](#architecture-and-system-design)
- [Causal measurement and digital twins](#causal-measurement-and-digital-twins)
- [Policy evolution and governance](#policy-evolution-and-governance)
- [Google integrations](#google-integrations)
- [Quick start](#quick-start)
- [API and deployment](#api-and-deployment)
- [Evaluation and security](#evaluation-and-security)
- [Animated graphics](#animated-graphics)
- [Roadmap](#roadmap)

## Capabilities

| Area | Implemented scope | Validation boundary |
|---|---|---|
| Campaign digital twin | Seeded synthetic geo clusters and diminishing-return curves | Not trained on customer data |
| Cross-channel budget | Four integer allocations, fixed total, constrained catalog | No real spend or bid mutation |
| Creative intelligence | Three bounded synthetic creative strategies | No actual media generation |
| Geo causal analysis | Paired difference-in-differences, randomization test, iROAS | Design assumptions external |
| Gemini strategy discovery | Optional structured policy JSON via GenAI SDK | Live calls pending |
| Model/harness research | Fixed policy search and optional model proposer | No model training or autonomous optimizer rewriting |
| Multi-generation evolution | Offline bounded sequence, stop on rejection | Not sustained recursive intelligence improvement |
| Evidence graph | Typed version lineage, bounded graph retrieval | Optional Gemini embeddings not live tested |
| Parallel evaluation | Local process pool, bounded concurrency | Multi-host cluster not implemented |
| Meridian MMM | Real SDK bridge accepting InputData/ModelSpec | No data pipeline or fitted model validated |
| Google Ads | Test-account verification and campaign read | Credentials required |
| GA4 | Aggregate sessions and key events | Credentials required |
| BigQuery | Fixed aggregate query with bytes cap | Authorized dataset required |
| ADK | Read-only agent factory | Runtime session not tested |
| MCP | Read-only stdio tools | Client interoperability pending |
| Governance | CAS release, latest rollback, audit chain | Single trust domain |
| Serving | REST, CLI, Docker, Compose, Kubernetes sample | Production deployment unverified |
| Native GeoX/A2A, DV360/SA360, CM360, Merchant Center | Roadmap | Not implemented |

## Architecture and system design

![Marketing orchestration](docs/graphics/orchestration.svg)

The typed plan includes budget, creative and measurement roles. The optional ADK agent reads the current synthetic plan and cannot activate a campaign. The decision path is separate from experiment generation, evidence storage and release authorization.

![Allocation](docs/graphics/allocation.svg)

The four channels each receive between one and five integer units. Total allocation is always ten units, or 10,000 synthetic currency units per geo. Search enumerates legal allocations and creative labels. This keeps the experiment interpretable and avoids uncontrolled spending.

![Registry](docs/graphics/storage.svg)

Policy identity is SHA-256 of canonical JSON. Study records contain baseline/candidate IDs, evidence, both random seeds, status and timestamps. The active pointer and approval audit event update atomically with SQLite transactions. Read-only graph retrieval uses the same local registry.

![Parallel experiment search](docs/graphics/distributed.svg)

A bounded process pool distributes candidate scoring on a synthetic training population. Each score is deterministic for fixed data, with hash-based tie breaking. This is local multiprocessing, not a deployed GKE or Ray cluster.

Read [detailed system design](docs/DESIGN.md) for domain model, data contracts, complexity, consistency and failure semantics.

## Causal measurement and digital twins

![Synthetic digital twin](docs/graphics/twin.svg)

Each synthetic geo has demand, channel response, saturation, creative multiplier, organic revenue and shared noise. Channel incremental revenue follows a concave response curve. Net utility subtracts total spend. Equal budgets and common geo draws make baseline/candidate comparison transparent under the simulator assumptions.

![Geographic experimentation](docs/graphics/causal.svg)

The geo experiment analyzer consumes matched-pair aggregate pre/post outcomes. It computes the treated-minus-control change, approximate confidence interval, a sign-flip randomization test, and incremental ROAS if incremental spend is positive. Actual randomized assignment, no spillover and correct matching must be independently verified. This is not native GeoX.

![Meridian](docs/graphics/meridian.svg)

The optional Meridian SDK bridge accepts a caller-supplied InputData and ModelSpec, samples prior and posterior distributions, and returns the real model object. Full data construction, convergence diagnostics and budget optimization using the fitted model are not implemented. Model fitting requires separate compute and independent statistical review.

## Policy evolution and governance

![Evolution](docs/graphics/evolution.svg)

1. Select current immutable baseline.
2. Generate independent training and holdout seeds.
3. Search the bounded policy catalog or request a validated Gemini proposal.
4. Freeze exactly one finalist and evaluate on holdout markets.
5. Reject identical policies, nonpositive paired lower bounds, unequal spend or excessive geo-level regressions.
6. Persist pending or rejected evidence.
7. Promote a passing candidate only after explicit operator approval and expected baseline comparison.

![Gemini proposals](docs/graphics/gemini.svg)

Gemini receives aggregate synthetic training metrics only. Structured output is parsed and validated against the immutable Policy type. No code execution, agent permission changes, tool invocation or external activation are exposed to the model.

![Marketing knowledge graph](docs/graphics/graphrag.svg)

The experience graph connects studies to baseline/candidate versions and exposes bounded lexical retrieval. Optional Gemini embeddings rerank the same graph candidates. The retrieved evidence includes content hashes and source identities. No real customer profiles or global ANN index is included.

![Governance](docs/graphics/governance.svg)

A versioned pending candidate may become active only when the operator provides the current baseline hash. Rollback may undo the latest active release. Offline research automatically advances only its own synthetic baseline after a passing gate; it never promotes the actual registry. This is bounded configuration evolution, not unrestricted recursive self-improvement of AI capabilities.

## Google integrations

![Google adapters](docs/graphics/google.svg)

| Google product | Connection |
|---|---|
| Google Ads | Fixed read-only queries against verified test accounts |
| GA4 | Aggregate sessions/keyEvents via Analytics Data API |
| BigQuery | Fixed aggregate channel query, maximum bytes billed |
| Gemini | Structured policy proposals and optional embeddings |
| Vertex AI | Configurable through GenAI SDK credentials/environment |
| Google ADK | Read-only agent factory |
| Meridian | Real SDK model sampling bridge |
| Google Marketing Platform | Strategic alignment, no proprietary integration |
| GeoX, DV360, SA360, CM360, Merchant Center | Proposed adapters |

![ADK and MCP](docs/graphics/mcp.svg)

MCP exposes current synthetic campaign plan and experiment evidence as read-only local tools. ADK uses a read-only plan tool. Separate API credentials and authorized test accounts are required for Google reads. No Ads mutate service is called. See [Google integration runbook](docs/GOOGLE.md).

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev,api]'
python -m pytest -q
gme --db demo.db active
gme --db demo.db experiment --n 60
gme --db demo.db history
gme research --n 60 --generations 3 --workers 2
python -m gme.causal
python bench/run.py
```

Inspect the full experiment report. A rejected result is normal. To promote a passing pending study, use the exact study ID and baseline hash:

```bash
gme --db demo.db promote STUDY_ID BASELINE_HASH
gme --db demo.db rollback STUDY_ID
gme --db demo.db verify
```

Optional Google integrations:

```bash
pip install -e '.[google]'
# Configure authorized credentials, model and account IDs.
gme --db demo.db experiment --n 60 --gemini
gme --db demo.db evidence study:STUDY_ID 'campaign outcome' --semantic
gme google-read ads-test --confirm-authorized-read
gme google-read ga4 --confirm-authorized-read
gme google-read bigquery --confirm-authorized-read
```

No network calls are needed for the default offline path.

## API and deployment

Generate separate random ASCII read/operator tokens (at least 32 characters). Set GME_READ_TOKEN, GME_OPERATOR_TOKEN, GME_DB.

```bash
uvicorn gme.api:create_app --factory --host 127.0.0.1 --port 8080 --workers 1
curl -fsS -X POST http://127.0.0.1:8080/v1/studies \
  -H "Authorization: Bearer $GME_OPERATOR_TOKEN" \
  -H 'Content-Type: application/json' -d '{"n":60}'
```

| Endpoint | Role | Description |
|---|---|---|
| GET /healthz | public | Process health |
| GET /v1/active | reader | Current policy and synthetic plan |
| GET /v1/history | reader | Study index |
| GET /v1/studies/{id} | reader | Full study evidence |
| POST /v1/studies | operator | Create offline study |
| POST /v1/studies/{id}/promote | operator | Expected-baseline release |
| POST /v1/studies/{id}/rollback | operator | Latest active rollback |
| GET /v1/evidence | reader | Bounded lexical graph retrieval |
| GET /v1/audit | operator | Audit chain check |

![Deployment](docs/graphics/deployment.svg)

Docker Compose uses a local port and persistent state volume. Kubernetes sample is one replica, non-root, read-only root filesystem and PVC. Supply a built image, Secret and trusted TLS gateway. One worker is the intended SQLite topology. Do not expose unauthenticated public endpoints beyond liveness.

## Evaluation and security

![Security](docs/graphics/security.svg)

All offline data are synthetic aggregates. Real external experiment CSV requires explicit authorization confirmation and exact aggregate schema. See [evaluation protocol](docs/EVALUATION.md) and [security](SECURITY.md). CI covers regression tests and SVG XML validation; check actual Actions status. Model calls, optional SDKs and production deployments must be separately validated. No benchmarks are fabricated.

## Repository layout

```text
gme/
  core.py          Synthetic digital twin and bounded policy catalog
  causal.py        Paired geo analysis and randomization test
  registry.py      Durable evidence and release control
  gemini.py        Structured proposals and embeddings
  evidence.py      Graph-grounded retrieval
  research.py      Multi-generation offline search
  google_data.py   Ads test, GA4 and BigQuery reads
  mmm.py           Meridian SDK bridge
  adk_agent.py     Read-only ADK factory
  mcp_server.py    Read-only MCP tools
  api.py           Role-authenticated control plane
  cli.py           Research and integration CLI
tests/             Regression tests
bench/             Measured synthetic benchmark
docs/              Architecture, runbooks, diagrams
deploy/            Kubernetes reference
.github/workflows/ CI
```

## Animated graphics

These original SVG diagrams use local vector shapes and declarative SMIL animation, without JavaScript or remote assets. Static labels remain readable if GitHub suppresses animation. They illustrate architecture, not measured performance.

![Animated Platform architecture](docs/animations/architecture.svg)

![Animated Bounded evolution loop](docs/animations/evolution.svg)

![Animated Advertising digital twin](docs/animations/twin.svg)

![Animated Geo experiment design](docs/animations/causal.svg)

![Animated Gemini structured proposal](docs/animations/gemini.svg)

![Animated Release state machine](docs/animations/governance.svg)

![Animated Parallel experiments](docs/animations/distributed.svg)

## Roadmap

![Research roadmap](docs/graphics/roadmap.svg)

- Verify live Google SDK credentials, ADK runtime, Gemini proposals and embeddings.
- Complete Meridian input pipeline, convergence diagnostics, causal calibration and budget analysis.
- Integrate GeoX, A2A, DV360, SA360, CM360 and Merchant Center read-only APIs.
- Add distributed experiment queue, production observability, tenant isolation and security review.
- Evaluate real authorized aggregate experiments and statistically valid incremental lift.
- Extend campaign twin to temporal dynamics, cooperative learning and multimodal asset evaluation.

This release is a production-oriented, independently scoped reference implementation, not a production-proven Google marketing platform.


## Advanced campaign research extension

![Temporal campaign research](docs/graphics/temporal.svg)

The multi-period synthetic twin models up to 52 weeks with bounded carryover, diminishing returns and seasonal demand. It fixes aggregate spend each week and reports per-channel incremental outcomes. This is an authored simulator, not a fitted MMM.

A cooperative learning module uses two independent tabular bandit agents for feasible allocation and creative selection. They share synthetic net value as reward, and the resulting policy is evaluated on a separate synthetic holdout. This is one-step reinforcement learning, not deep temporal MARL.

The optional Ray runner evaluates the bounded catalog in explicit task waves on an authorized private cluster. Multi-host performance is not validated. A static HTML evidence dashboard renders actual local studies and synthetic time series. The load harness measures local CPU evaluation throughput and p50/p95/p99 latency with Python allocation peak; it does not measure production service throughput.

```bash
python -m gme.temporal --db demo.db --weeks 12 --n 24
python -m gme.learning --episodes 2000
python -m gme.dashboard --db demo.db --out dashboard.html
python bench/scale.py --n 500 --requests 100 --workers 4
pip install -e '.[distributed]'
# Requires an already provisioned, authorized Ray cluster.
python -m gme.distributed --workers 4 --confirm-private-cluster
```

![Animated temporal research](docs/animations/temporal.svg)

These modules extend the initial roadmap but do not imply real campaign activation, calibrated causal effects, production-scale validation or unrestricted AI self-improvement. The temporal and team simulators are separate analysis/research paths; the original release gate still uses the one-period aggregate twin.
