# System design and architecture

## 1. Problem and scope

Google Marketing Platform brings together advertising, analytics and measurement. This independent reference explores how a bounded campaign decision policy can be improved using explicit synthetic outcomes, controlled experimentation and repeatable evaluation. It does not implement proprietary Google Ads bidding or Ask Advisor internals. The model proposes configurations, not executable code. No live advertising action or individual-level targeting is present.

## 2. Control plane and data plane

The control plane serves authenticated study, history, evidence and release APIs. The data plane is a synthetic geo-level response simulator plus fixed read-only Google SDK adapters. The optional ADK agent and MCP tools only inspect local synthetic plans/evidence. No model has registry mutation authority. The experimental training loop and release gate are separate: a candidate is frozen before holdout evaluation, persisted with provenance, and promoted only by an operator who supplies the expected baseline hash.

## 3. Domain model and budget

A policy holds four integer allocations, one per Search, YouTube, Display and Shopping, summing to ten. Each channel receives between one and five units. The synthetic budget per geo is 10,000 currency-neutral units, each unit allocating 1,000. Creative is one of benefit, education, comparison. The catalog enumerates every legal combination. Each geo has demand, response and saturation parameters, creative response multipliers and organic value. These are generated from a seeded RNG.

Incremental revenue for channel i is response_i * saturation_i * (1-exp(-spend_i/saturation_i)) scaled by geo demand and creative factor. Organic value and a shared noise draw form total revenue; net utility = incremental revenue minus spend. The simulator explicitly supplies the no-ad counterfactual; the resulting iROAS is a synthetic structural calculation, not an estimate from observed campaigns.

## 4. Evolution and independent gate

Catalog search evaluates all feasible policies on a training population. An optional Gemini proposer sees only aggregate baseline training metrics and a validated policy shape; output is parsed as JSON then validated by the same immutable Policy constructor. The model cannot mutate the gate or source. A separate randomly seeded holdout is evaluated exactly once for each candidate. The gate requires same spend, positive approximate paired 95% lower bound for per-geo net utility, and at most 35% geos with regression. Identical configurations are rejected. The public simulator and maximum three studies per baseline are not a rigorous repeated-testing correction. For real studies preregister the estimand and test schedule and use independent data.

Offline generations run up to five iterations and stop on first rejection. The next local baseline changes only after the fixed gate passes. No deployed registry is changed by the offline loop. The search space is fixed; this is bounded configuration improvement, not autonomous recursive improvement of the optimizer itself.

## 5. Geographic incrementality

Each row supplies aggregate treated and control geo pre/post revenue and incremental spend. The paired difference-in-differences subtracts control change from treated change. Under valid matched-pair randomized assignment, the sign-flip Monte Carlo test approximates a sharp-null randomization p-value. The interval uses a normal approximation across pair differences; small-sample inference should be reviewed. Incremental ROAS is total paired estimated lift / incremental spend. The code cannot verify randomization, spillover, parallel trends, correct matching, attribution lag or spend measurement. It is not the Meridian GeoX library.

## 6. Meridian integration

gme.mmm.fit accepts a real, caller-constructed Meridian InputData and optional ModelSpec, invokes sample_prior and sample_posterior under explicit computational bounds, and returns the SDK model. Data construction and diagnostics are not automated. The model must be independently checked for identification, priors, convergence, posterior predictive fit and uncertainty before use. See upstream official notebook. No calibration or actual fit is claimed.

## 7. Evidence and GraphRAG

Nodes are immutable policy identities and study IDs. Directed edges link study to baseline/candidate and reverse study relationships. A depth-3 traversal visits at most 50 nodes. Lexical scoring is default; explicit opt-in uses Gemini embeddings and cosine reranking of those candidates. Evidence records include content hash, source ID and distance. This is bounded graph-grounded retrieval, not a full global semantic search engine. No raw customer records exist.

## 8. Database and transaction boundaries

SQLite tables: policy(id,body), active(k,id), study(id,baseline,candidate,report,status,created), audit(seq,action,ref,at,prev,hash). The active pointer is guarded by foreign keys and BEGIN IMMEDIATE. Promotion updates pointer, study status and audit event in one transaction. Rollback can undo only the latest active promotion. The audit chain checks its own links; it is not signed and does not authenticate study payloads against a privileged database editor. WAL and FULL synchronous are used. Use SQLite online backup and test recovery.

## 9. Scale and concurrency

For P legal policies and N geos, search costs O(P*N) and each gate O(N). Process workers are bounded at 8, with each worker holding serialized data. The API admits one study per process. SQLite serializes writers; one worker/replica is the documented topology. No cross-node queue, distributed lease, exactly-once processing or autoscaling claim is made. Production migration would use Postgres, durable task leases and a separate stateless serving tier.

## 10. Security and privacy

Synthetic aggregates by default. Google SDK calls require explicit CLI authorization. Google Ads checks customer.test_account and reads at most 50 campaign statuses. GA4 reads aggregate sessions/keyEvents over seven days. BigQuery accepts a validated fully-qualified configured aggregate table, fixed SQL and a maximum bytes billed limit. No arbitrary SQL, account mutation, personal attributes or user-level export. Require appropriate scopes, account consent, private ingress, TLS, separate IAM principals and least privilege. Tokens are static roles in one trust domain, not SSO or tenant isolation. Untrusted model output never executes code.

## 11. Failure handling

Malformed allocations fail validation; unavailable SDK/credentials cause visible errors, not fabricated data. A failed gate persists rejected evidence. Stale approval rejects; latest rollback restores baseline. Database lock, corruption, external rate limiting and resource exhaustion require operational handling. API exposes health and bounded history. Add structured telemetry, quotas, monitoring and load tests before production.

## 12. Engineering roadmap

Verified live Gemini, ADK and embedding calls; SDK version-lock and tests; authorized real aggregates; full Meridian calibration and diagnostics; native GeoX and A2A integration; Google Ads experiment read endpoints, DV360, SA360, CM360 and Merchant Center adapters; consent-aware data contracts; Ray or GKE worker orchestration; end-to-end load testing; independent security review. These are not current claims.
