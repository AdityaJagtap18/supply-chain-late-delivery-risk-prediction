# Interview Knowledge Map

Each topic below is a graph node (`InterviewTopic`, `interview.*`) linked by `RELATED_TO` edges to
the components, decisions and failure scenarios that back it. Open any linked node id in the
explorer's search box to jump straight to its evidence.

---

## Project design

**Node:** none dedicated — draw from `project.supply-chain-optimization`, the seven ADRs
(`decision.adr-0001` … `decision.adr-0007`), and `docs/PRD.md`.

- What problem does this solve, and for whom? (Operations user triaging at-risk orders.)
- Why four separate services instead of a monolith? → `interview.architecture-overview`.
- What's genuinely implemented vs. a documented placeholder? → see
  `graph_statistics.json`'s `implementation_status` breakdown: 133 IMPLEMENTED, 4
  PARTIALLY_IMPLEMENTED, 2 UNTESTED, 1 UNVERIFIED, 0 PLANNED.

## Architecture — `interview.architecture-overview`

Linked: `project.supply-chain-optimization`, `module.frontend`, `module.backend`,
`module.ml-service`, `module.database`.

- Walk the request path frontend → backend → ml-service → artifacts (see `architecture.md` §2.1).
- Why is the ML service a separate process, never in-process? (ADR-0004 — explicit, not assumed.)
- Why is scoring batch, not per-order synchronous? (`requirement.fr-031-batch-scoring`,
  `service.batch-scoring-service`.)

## Backend — `controller.*`, `service.order-service`, `service.batch-scoring-service`

- Layering: Controller → Service → Repository → Entity, Spring Data JPA throughout.
- `class.risk-band-thresholds`: a documented, *not yet calibrated* business decision — good
  example of distinguishing "shipped" from "finished."
- `class.cache-config`: why a single-instance cache, and why Redis was deliberately not added yet
  (`limitation.redis-not-introduced`) — a trade-off made on evidence (no cross-instance traffic
  need), not oversight.

## Frontend — `module.frontend`, `interview.frontend-architecture`

- Angular 18 standalone components, signal-based state, `guard.auth-guard`.
- Two independent caches in this app (backend Spring cache + a 10s client cache in
  `service.frontend-order-service`) with exactly one shared invalidation trigger
  (`triggerBatchScoring()` success) — a good "describe a subtle bug class you avoided" story.
- `component.architecture-graph` already existed in this app before this knowledge-graph project
  — a smaller, hand-curated 9-node Cytoscape graph. Be ready to explain the difference in scope
  between that component and this standalone explorer if asked.

## Databases — `interview.data-model`

Linked: `database.postgresql`, `table.order`, `table.risk-assessment`,
`decision.adr-0003-database-selection`.

- Why PostgreSQL over a NoSQL store? → ADR-0003.
- Why does `risk_assessment` have a JSONB `feature_snapshot` column, and what is it *not* used for
  (not audit, not debugging — purely re-score avoidance)? → `entity.risk-assessment`'s
  `description`, `service.batch-scoring-service`'s fingerprinting logic.

## AI/ML — `interview.ml-inference-design`

Linked: `service.ml-inference-api`, `class.scoring-engine`, `class.model-loader`,
`model.adaboost-late-delivery-risk`, `decision.adr-0004-ml-inference-architecture`,
`backgroundjob.train-model-script`.

- Encoding-consistency rule: encoders fit once, at training time, never refit at serving time.
- Leakage-free training: train-fold-only fitting, out-of-fold encoding for high-cardinality
  `customerId`. Good opportunity to explain *why* leakage matters for a production model.
- The three honest-failure behaviors (`interview.reliability-failure-handling`) are a strong
  answer to "tell me about a time you chose correctness over availability."
- Be ready to say explicitly: there is no LLM, no RAG, no vector store in this system — the "AI"
  here is a single self-trained scikit-learn classifier. Don't overstate it.

## Security — `interview.security-model`

Linked: `middleware.security-config`, `class.login-rate-limiter`, `middleware.rate-limit-filter`,
`decision.adr-0005-authentication-strategy`, `tradeoff.csrf-disabled`.

- Session auth + CORS allow-list + two layers of rate limiting + audit logging that deliberately
  excludes quasi-identifiers from log lines.
- The CSRF trade-off is the single best "known limitation, said out loud" example in this
  repository — it's in the code's own Javadoc, not something this audit discovered independently.
  Practice explaining *why* disabling it was the minimal choice given the stated requirements,
  and what you'd do differently for a real deployment.

## Performance — `interview.performance-caching`

Linked: `cache.orders-listing-cache`, `class.cache-config`, `service.order-service`,
`limitation.redis-not-introduced`.

- Where the N+1 problem would appear without the cache, and why TTL + one invalidation trigger
  was sufficient here.

## Scalability

No dedicated node (no scalability work has been done beyond the caching above) — if asked, the
honest answer, backed by the graph, is: single-instance cache, no message queue, no horizontal
scaling story yet documented. Treat this as a genuine gap, not something to paper over.

## Reliability — `interview.reliability-failure-handling`

Linked: `failurescenario.ml-service-unreachable`, `failurescenario.unseen-category-per-order`,
`failurescenario.model-not-loaded`, `service.batch-scoring-service`.

- Contrast whole-batch-abort vs. per-order-skip semantics, and why each was the right granularity
  for its failure class.

## Deployment — `interview.deployment-cicd`

Linked: `ciworkflow.github-actions-deploy`, `deployment.docker-compose-prod`,
`deployment.vps-hostinger`, `decision.adr-0006-deployment-architecture`.

- Test → build → push-to-GHCR → SSH-deploy pipeline; the VPS only ever *pulls* pre-built images.
- Known gap you should be upfront about: frontend unit tests are not run in CI
  (`limitation.frontend-tests-not-run-in-ci`) — only `npm run build`.

## Engineering trade-offs

The graph's four `Limitation`/`TechnicalDebt`/`TradeOff` nodes are the project's own self-aware
gap list — use them directly as "tell me about a limitation of your own system" answers:

1. `tradeoff.csrf-disabled` — minimal choice vs. documented requirement scope.
2. `limitation.redis-not-introduced` — not adding infrastructure the traffic doesn't justify yet.
3. `limitation.batch-cadence-not-finalized` — explicitly TBD, not silently defaulted.
4. `limitation.risk-band-thresholds-not-calibrated` — a first cut, with the real metrics it
   should eventually be checked against already sitting in `artifacts/encoders.json`.

Plus two findings surfaced by *this audit* rather than already documented in the repo:

5. `limitation.frontend-tests-not-run-in-ci`.
6. `technicaldebt.docker-compose-comment-stale`.
