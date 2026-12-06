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

## v0.3 expanded Google ecosystem integrations

See the final v0.3 integration matrix and runbook for the latest scope. Earlier sections describe historical releases.

## v0.2 advanced engineering extension

The final capability table describes the current extension; the initial table below describes v0.1 scope.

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


## v0.2 advanced Google integrations and intelligence

| Capability | Current implementation | Validation boundary |
|---|---|---|
| DV360, SA360, CM360, Merchant | Fixed read-only metadata reporting endpoints | Real credentials not tested |
| Meridian MMM | Validated aggregate panel, native fitting, serialized model, R-hat and reviewed optimizer | No real fit executed |
| Meridian GeoX | Native heavy-up design export and post-test analysis | SDK and real experiment results unverified |
| Multimodal creative intelligence | Gemini image/video rubric with explicit upload approval | Live calls and human validation pending |
| Deep cooperative RL | Two PyTorch networks, temporal shared reward and independent frozen holdout | Training and holdout not executed here |
| Model/harness comparison | Bounded Gemini model and proposal-count search | Live models not evaluated |
| A2A | Native ADK to_a2a factory | Protocol/client interoperability unverified |
| Tenant separation | Distinct credentials and SQLite files | Shared process, no enterprise certification |
| Real-world incrementality | Authorized aggregate paired analysis and native GeoX workflows | No real dataset supplied |
| Load benchmark | Local HTTP throughput, latency and error measurement | Production scale not measured |
| Autonomous recursive self-improvement | Bounded offline policy evolution, neural policy training and harness comparisons | No autonomous source, evaluator, privilege or weight rewriting by an agent |

![Native Google integrations](docs/graphics/native.svg)

![Animated Native Google integrations](docs/animations/native.svg)

![Meridian and GeoX pipeline](docs/graphics/mmm-pipeline.svg)

![Animated Meridian and GeoX pipeline](docs/animations/mmm-pipeline.svg)

![Deep cooperative learning](docs/graphics/deep-team.svg)

![Animated Deep cooperative learning](docs/animations/deep-team.svg)

![Model and harness comparison](docs/graphics/harness.svg)

![Animated Model and harness comparison](docs/animations/harness.svg)

![Tenant-bound serving](docs/graphics/tenants.svg)

![Animated Tenant-bound serving](docs/animations/tenants.svg)

### Advanced installation and execution

```bash
pip install -e '.[google,api,dev]'
# Prefer separate environments for heavy dependencies.
pip install -e '.[mmm,geox]'
pip install -e '.[deep]'
pip install -e '.[adk,a2a]'

python -m gme.google_extended dv360 --confirm-authorized-read
python -m gme.google_extended sa360 --confirm-authorized-read
python -m gme.google_extended cm360 --confirm-authorized-read
python -m gme.google_extended merchant --confirm-authorized-read
python -m gme.mmm_pipeline panel.csv reports/mmm --confirm-authorized-aggregates
python -m gme.geox design daily.csv --budget-pct 0.5 --out reports/design --confirm-authorized-aggregates
python -m gme.geox analyze full.csv reports/design/candidate-1.json --start 2026-09-01 --end 2026-09-28 --confirm-authorized-aggregates
python -m gme.multimodal creative.png "Approved creative brief" --confirm-authorized-upload
python -m gme.deep_learning --episodes 500 --horizon 8
python -m gme.harness --models MODEL_A MODEL_B --confirm-network
uvicorn gme.a2a_server:create_app --factory --host 127.0.0.1 --port 8090
uvicorn gme.tenants:create_tenant_app --factory --workers 1
python bench/http_load.py --requests 1000 --workers 16
```

**MMM aggregate schema**: geo,time,revenue,population,control,search_media,search_spend,youtube_media,youtube_spend,display_media,display_spend,shopping_media,shopping_spend. Require stable population, weekly cadence and a balanced panel. The CLI saves diagnostics and model but deliberately does not automatically optimize. Use optimize_reviewed only after independent fit review.

**GeoX aggregate schema**: date,location,conversions,spend. The example dates are illustrative; use actual prespecified experiment dates. Budget-pct 0.5 represents a 50% increase constraint. Do not run or change an advertising campaign from this platform.

**Credentials**: GME_DV360_TOKEN / GME_DV360_ADVERTISER; GME_SA360_TOKEN / GME_SA360_CUSTOMER (optional GME_SA360_LOGIN); GME_CM360_TOKEN / GME_CM360_PROFILE; GME_MERCHANT_TOKEN. Use scoped access tokens from authorized accounts. Gemini uses the documented SDK credential configuration and GME_GEMINI_MODEL / GME_EMBED_MODEL. The optional Gemini smoke workflow is manually triggered and uses repository secrets/variables. It can incur model charges.

**Tenancy**: GME_TENANT_ROOT points to private state; GME_TENANTS_JSON is a secret object keyed by tenant slugs, with distinct reader and operator credentials of 32+ ASCII characters each. Routes are /tenants/{slug}/v1/active and other mounted routes. Shared runtime identity remains a trust boundary.

See [advanced system design and integration runbook](docs/ENTERPRISE.md) for failure modes, statistical assumptions, integration references and deployment limitations. No real credentialed calls, causal outcomes, trained model convergence, enterprise security certification or production-scale performance are claimed. Unrestricted recursive self-improvement is not implemented.


## v0.3 — Google ecosystem integration matrix

![Google integration architecture](docs/graphics/integrations-v3.svg)

| Google technology | Implemented integration | Boundary |
|---|---|---|
| Gemini | Typed marketing planning, policy proposal, embeddings, rubric evaluation | Live model calls unverified |
| AlphaEvolve | Inspired typed allocation algorithm discovery, population evolution, independent gate | No proprietary AlphaEvolve access or arbitrary code evolution |
| Google Ads API | Test-account status operations, paused Search campaign and budget creation, validate-only | No production activation or full campaign lifecycle |
| GA4 | Native aggregate five-step commerce funnel | Preview API, no individual tracking |
| Meridian and GeoX | Native model fit, reviewed optimizer, native design and analysis | SDK execution, data and results unverified |
| BigQuery | Daily aggregate warehouse query, fixed schema, date and cost caps | No deployed ETL pipeline or scale verification |
| Vertex AI | CustomJob training, synthetic held-out evaluation, artifact digest and model registry | No job executed, no endpoint deployed |
| Veo | GA Cloud video generation and bounded rubric refinement | Live call unverified, no ad publication |
| Nano Banana | Gemini Interactions image generation and bounded rubric refinement | Live call unverified |
| Merchant Center | Product list and lexical commerce recommendations | First 50 products only; live access unverified |
| Universal Commerce Protocol | Versioned profile discovery and approved sandbox cart handoff | No native payment, checkout completion or onboarding certification |
| Google ADK | Sequential specialist budget, measurement, creative and synthesis agents | Full live runtime unverified |
| MCP | Five local read-only marketing tools | Interoperability unverified |

### Architecture gallery

![Google integration architecture](docs/graphics/integrations-v3.svg)

![Animated Google integration architecture](docs/animations/integrations-v3.svg)

![Creative evolution workflow](docs/graphics/creative-evolution.svg)

![Animated Creative evolution workflow](docs/animations/creative-evolution.svg)

![Agentic commerce handoff](docs/graphics/commerce-ucp.svg)

![Animated Agentic commerce handoff](docs/animations/commerce-ucp.svg)

![Vertex training and evaluation](docs/graphics/vertex-training.svg)

![Animated Vertex training and evaluation](docs/animations/vertex-training.svg)

![Test-account campaign execution](docs/graphics/ads-test.svg)

![Animated Test-account campaign execution](docs/animations/ads-test.svg)

![Typed algorithm discovery](docs/graphics/algorithm.svg)

![Animated Typed algorithm discovery](docs/animations/algorithm.svg)

### Execution and credentials

```bash
pip install -e '.[google,api,adk,mcp]'
pip install -e '.[vertex]'
python -m gme.algorithm_discovery --generations 4
python -m gme.marketing_planner --confirm-network
# Test accounts only; default invocation returns exact approval plan.
python -m gme.ads_execution CAMPAIGN_ID PAUSED
python -m gme.ads_execution CAMPAIGN_ID PAUSED --validate
python -m gme.ads_execution CAMPAIGN_ID PAUSED --apply-test --approval PLAN_DIGEST
python -m gme.ads_create GME-test-demo 1000000
python -m gme.ads_create GME-test-demo 1000000 --validate --approval PLAN_DIGEST
python -m gme.ads_create GME-test-demo 1000000 --apply-test --approval PLAN_DIGEST
python -m gme.journey_intelligence funnel --confirm-authorized-read
python -m gme.journey_intelligence warehouse --days 30 --confirm-authorized-read
python -m gme.commerce --query "running shoe" --confirm-authorized-read
python -m gme.ucp items.json --idempotency-key UUID --confirm-sandbox-transfer
python -m gme.creative_generation image "Original approved product brief" reports/image --rounds 2 --confirm-authorized-generation
python -m gme.creative_generation video "Original approved product brief" reports/video --rounds 2 --confirm-authorized-generation
python -m gme.vertex_training --output reports/local-training
# Build and publish Dockerfile.vertex to your authorized registry; pin its digest.
python -m gme.vertex train gs://YOUR_BUCKET/UNIQUE_PREFIX --confirm-cloud-cost
python -m gme.vertex register gs://YOUR_BUCKET/UNIQUE_PREFIX --approval REVIEWED_REPORT_DIGEST
python -m gme.mcp_server
```

Environment: GME_GA4_TOKEN and GME_GA4_PROPERTY; GME_BQ_DAILY_TABLE; GME_MERCHANT_ACCOUNT and GME_MERCHANT_TOKEN; GME_UCP_MERCHANT_ORIGIN, GME_UCP_CART_ENDPOINT, GME_UCP_SANDBOX_TOKEN; GME_GCP_PROJECT, GME_GCP_REGION, GME_VERTEX_STAGING, GME_VERTEX_SERVICE_ACCOUNT, GME_TRAIN_IMAGE, GME_VERTEX_SERVING_IMAGE. Use least-privilege separate scopes. For Nano Banana select GME_IMAGE_MODEL (default gemini-nano-banana-2.1) with SDK API key; Veo uses authorized Cloud ADC, GME_VEO_MODEL (default veo-3.1-generate-001) and GME_VEO_GCS_PREFIX. The old Veo 3.1 Gemini Developer API preview was retired October 22, 2026. Use the GA Cloud path. Model and API availability depend on account and region.

See [complete integration architecture, approval model and runbook](docs/INTEGRATIONS.md) for data contracts, failure handling, security and limitations. All prior architecture graphics remain in the README. The v0.3 scope supersedes earlier statements about read-only Ads support, ADK single-agent factory and absent media/commerce adapters. The explicit test-only CLIs are not exposed to agents. No live SDK calls, purchases, ads, training jobs or generated videos were executed here. Green CI and full production readiness are not established.
