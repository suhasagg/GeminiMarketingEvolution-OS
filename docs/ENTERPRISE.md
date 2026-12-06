# Advanced Google marketing engineering extension (v0.2)

## Integration boundaries and system components
The fixed read-only reporting adapters use DV360 v4 campaigns, SA360 v0 search, CM360 v5 advertisers, and Merchant accounts v1. Each endpoint has a separate environment-provided OAuth access token; tokens must be scoped and refreshed by the operator. SA360 uses POST for reporting, not mutation. Outputs are capped at 50 rows and report incomplete pagination. No automatic credential refresh, write or activation is implemented. Use account roles restricting access to reports. No raw customer identifiers enter the model.

## Meridian MMM
The pipeline validates a complete aggregate geo/week panel (52–260 weeks, 1–100 geos) with revenue, population, one control and channel-level media and spend. It creates native Meridian InputData, samples a model with four chains and writes a serialized model and rank-normalized R-hat diagnostic to a new directory. R-hat fails closed if undefined or above 1.01. It does not alone establish convergence or identifiability. Independent review of effective sample size, divergences, priors, model specification, predictive fit and confounding is mandatory before optimization. The separately callable optimize_reviewed function invokes the real BudgetOptimizer only after explicit confirmation and a passing R-hat gate. No real fit, calibration or budget improvement is claimed.

## Native GeoX
Design consumes a complete daily aggregate pretest panel. It invokes native heavy-up, time-based regression and stratified assignment with a fractional budget increase cap (0–1), exports ranked designs and metrics to a private directory. A separate analysis command loads a selected design JSON, takes the full pretest/test panel and a fixed analysis window, calls native GeoX analyze, and returns per-cell lift, percentage lift and iCPD estimates. Real experiment execution is not automated. Ensure data definitions, actual implementation, geography assignments, power, costs and inference quality are independently reviewed. The existing paired randomization estimator remains an independent comparator. Automatic calibration of MMM ROI priors is not included.

## Multimodal creative evaluation
Explicitly authorized local image/video inputs up to 8 MB go to Gemini. Structured output gives a four-criterion rubric (brief alignment, clarity, visual coherence, brand consistency) and bounded observations. No identity or sensitive-trait inference, activation or performance prediction. Treat rubric judgments as subjective evidence requiring human review; do not substitute for actual creative tests.

## Deep cooperative learning
Two PyTorch policies select a legal budget allocation and creative action. They share a temporal synthetic reward with carryover and saturation. REINFORCE uses discounted returns, entropy regularization and gradient clipping. Frozen greedy policies are evaluated on independent synthetic markets versus a fixed allocation across the same horizon. A separate static gate evaluates the first-step candidate. This is bounded neural policy training, not an optimizer that modifies itself, and does not establish real-world improvement.

## Model/harness comparison
Compares a fixed catalog search and up to two Gemini model IDs with one or two proposals. Training selects one finalist; holdout is used once. Catalog search is an exhaustive comparator in this finite space, so model-generated proposals are not guaranteed superior. No source, evaluator, privilege or model weight modification is exposed to a model.

## A2A and tenant serving
Native ADK to_a2a factory exposes only the local read-only plan tool. Bind loopback and use an independently authenticated gateway for any deployment. Verify protocol and SDK compatibility. Tenant startup config binds each tenant to distinct reader/operator tokens and a separate SQLite database. Shared process and OS identity remain common trust boundaries. Production requires separate workload identities, IAM, per-tenant encryption, quotas, network policies, backup and security review.

## Observability and performance
Local HTTP benchmark measures success rate, successful RPS, p50/p95/p99; CPU benchmark measures synthetic evaluation only. Record hardware, dependency versions, commit, load duration, errors and warmup. Do not extrapolate local results to production. Optional manual workflow exercises live Gemini proposal and embedding calls with configured secret and model variables; no live runs are claimed. Existing CI failure logs are unavailable and green CI has not been established.

## Official interfaces
- https://developers.google.com/display-video/api/reference/rest/v4/advertisers.campaigns/list
- https://developers.google.com/search-ads/reporting/api/reference/rest/v0/customers.searchAds360/search
- https://developers.google.com/doubleclick-advertisers/rest/v5/advertisers/list
- https://developers.google.com/merchant/api/reference/rest/accounts_v1/accounts/list
- https://developers.google.com/meridian/notebook/meridian-getting-started
- https://developers.google.com/meridian/geox/api-reference
- https://google.github.io/adk-docs/a2a/quickstart-exposing/
