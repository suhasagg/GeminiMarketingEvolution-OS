# v0.3 Google ecosystem integration architecture

## Authority and integration contract
The system is an independent reference, not a Google product. The model/research plane has no mutation tools. Explicit operator-only command-line operations are separated from ADK, MCP, research, and API service. No production campaign activation, order placement, payment credential collection or automated publication exists. External APIs may incur cost; credentials, IAM, product entitlements and sandbox account configuration are operator responsibilities. No real accounts were modified during development.

## Capability map
| Integration | Code | Current scope |
|---|---|---|
| Gemini | gemini.py, marketing_planner.py | Structured proposal, evidence and independently evaluated marketing plan |
| AlphaEvolve-inspired | algorithm_discovery.py | Fixed allocation DSL, population, selection, recombination and mutation; independent holdout |
| Google Ads | ads_execution.py, ads_create.py | Verified test-account status operations and atomic paused Search campaign/budget creation |
| GA4 | journey_intelligence.py | Native aggregate closed funnel, no user-level paths |
| Meridian / GeoX | mmm_pipeline.py, geox.py | Native fitting, diagnostics and reviewed optimization; design and analysis |
| BigQuery | google_data.py, journey_intelligence.py | Fixed aggregate warehouse queries, parameterized time bounds and bytes caps |
| Vertex AI | vertex.py, vertex_training.py, Dockerfile.vertex | Custom training, independently evaluated synthetic model, reviewed registry upload; no endpoint deployment |
| Veo | creative_generation.py | GA Cloud generation, private GCS artifacts, two-round rubric refinement |
| Nano Banana | creative_generation.py | Gemini Interactions image generation, two-round rubric refinement |
| Merchant | commerce.py | Product metadata and bounded lexical search |
| UCP | ucp.py | Versioned capability discovery and explicitly approved sandbox cart transfer; merchant handoff only |
| ADK | adk_agent.py | Sequential budget, measurement, creative and supervisor agents with read-only tools |
| MCP | mcp_server.py | Five read-only synthetic marketing tools |

## Campaign execution
Preview generates SHA-256 of exact plan. Operator may validate or apply using the test-only commands. Each request rechecks customer.test_account on the same customer ID. Status update uses validate_only before applying. Creation uses a single atomic mutate with temporary budget resource name, partial_failure disabled, paused status, restricted test budget and nonpolitical Search campaign. Unique name check prevents ordinary sequential duplicates; concurrent submissions and lost responses require manual reconciliation, not automatic retry. A digest confirms plan selection, not operator identity or signed authorization. Only trusted operators with test credentials can invoke these CLIs. No real ad creative, keyword/ad group deployment or production spend management is provided.

## Creative evolution
Nano Banana uses the current Interactions API, decodes output locally and checks its image encoding/size. Veo 3.1 Developer API preview was shut down October 22, 2026. The adapter uses the GA Cloud model veo-3.1-generate-001 and a unique configured GCS output prefix with bounded polling. Store the long-running operation ID for manual reconciliation. An authorized rubric evaluation checks four criteria; up to two rounds use only named low-score dimensions as feedback, not generated free-text instructions. No actual lift is measured and no asset is published. Larger video files require manual review.

## Vertex training and model registry
The example trains a RandomForestRegressor on synthetic geo response features using disjoint geo RNG seeds for train and holdout. It records MAE against a constant train-mean comparator, hashes the model artifact and emits an evaluation manifest. CustomJob uses an operator-pinned training container image and dedicated service account. GCS writes use if_generation_match=0 to avoid overwrite. Model registration requires exact passing report digest and matching model bytes, plus an independently approved serving image. Protect the reviewed GCS prefix against writes between validation and registration, and match serving container runtime/dependency versions to the artifact. Never load arbitrary joblib artifacts. Registration does not deploy a model. This is not Gemini fine-tuning.

## Commerce
The Merchant adapter reads the first 50 product metadata records, indicates pagination and ranks them lexically against a bounded query. UCP client discovers the pinned 2026-04-08 cart capability on an operator-configured merchant origin, uses a separately approved same-origin endpoint, no redirects, a sandbox token and UUID idempotency key. It sends bounded item IDs/quantities after explicit confirmation and checks the merchant handoff origin. It does not implement a merchant server, native checkout completion, identity linking, payments, order lifecycle, HTTP message signatures or Google onboarding certification. Production commerce requires a verified merchant integration, current capability/version negotiation and security review.

## ADK and MCP
ADK SequentialAgent executes specialist agents and a synthesis supervisor with explicit state output keys. All tools are local synthetic read-only functions. The A2A factory exposes this workflow only in a locally hosted reference; authenticated gateway, protocol and live agent session tests remain required. MCP stdio provides plan, evidence, measurement, history and geo example. No test mutation, cloud job, video generation or cart transfer is exposed as an agent tool.

## BigQuery and GA4
The warehouse query expects an authorized curated daily table with event_date (DATE), channel, spend, revenue, conversions. It limits date range to 90 days, 360 grouped rows and 500 MB billed per query. Upstream ingestion, scheduling, IAM, partition design and reconciliation are deployment responsibilities. GA4 uses the v1alpha funnel preview method with five commerce events, a 30-day range and aggregate rows. It does not provide person-level tracking or causal attribution.

## References
- https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/
- https://developers.google.com/google-ads/api/docs/best-practices/test-accounts
- https://developers.google.com/google-ads/api/docs/campaigns/budgets/assign-budgets
- https://developers.google.com/analytics/devguides/reporting/data/v1/funnels
- https://developers.google.com/merchant/api/reference/rest
- https://developers.google.com/merchant/ucp/implementation/2026-04-08/cart-api
- https://ai.google.dev/gemini-api/docs/image-generation
- https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/video/generate-videos-from-text
- https://docs.cloud.google.com/python/docs/reference/aiplatform/latest/google.cloud.aiplatform.CustomJob

## Verification status
Unit tests and mocked transport fixtures are supplied. No live service calls, model training job, campaign mutation, media generation or merchant transfer were performed here. Previous CI runs failed and logs were unavailable; the new commit must pass CI and independent staging/integration validation before a production claim. The evolutionary algorithm is AlphaEvolve-inspired, not access to proprietary AlphaEvolve, and does not rewrite source, weights, evaluators or permissions. The code is a bounded research and integration reference, not a production-certified system.
