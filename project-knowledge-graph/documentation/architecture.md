# Architecture (as represented in the Knowledge Graph)

This is a human-readable walk through `data/project_graph.json`. Every claim below names the
graph node(s) and/or repository file(s) it comes from — follow the node ids into the explorer
(`explorer/`) to see each one's full evidence, relationships and confidence level.

## 1. Project overview

**Supply Chain Late-Delivery-Risk Prediction** (`project.supply-chain-optimization`) is a
full-stack application that predicts, for each order, the risk that its delivery will be late,
and surfaces that risk to an operations user. It has four always-on runtime components plus one
offline subsystem:

| Module | Node id | Role |
|---|---|---|
| Frontend | `module.frontend` | Angular 18 SPA — dashboard, orders, batch-scoring trigger, ML monitoring, reports, settings. |
| Backend | `module.backend` | Spring Boot 3.3.4 / Java 21 REST API — auth, order/risk data, orchestrates batch scoring. |
| ML Service | `module.ml-service` | FastAPI / Python 3.12 — loads a trained model and serves predictions. |
| Database | `module.database` | PostgreSQL 16 — orders, customers, shipments, risk-assessment history. |
| Infra & CI/CD | `module.infra` | Docker Compose (dev/prod) + GitHub Actions. |
| Training pipeline (offline) | `subsystem.training-pipeline` | Developer-run scripts that produce the model artifact; not part of the running app. |

Every major decision behind this shape is recorded as an **Accepted** ADR (`decision.adr-0001`
through `decision.adr-0007`), each linked in the graph to the module it justifies.

## 2. Major subsystems and component interactions

### 2.1 Request path: browser → data

```
component.* (Angular pages)
  → service.frontend-order-service / service.frontend-auth-service / service.frontend-ml-monitoring-service
    → controller.order-controller / controller.auth-controller / controller.batch-scoring-controller / controller.system-controller
      → service.order-service / service.batch-scoring-service
        → repository.* (Spring Data JPA)
          → database.postgresql
```

Every backend endpoint except `/actuator/health`, `/api/ping` and `/api/ml-check` is protected by
`middleware.security-config` (session-based auth, ADR-0005). `controller.order-controller`
additionally writes an audit-log line (`securitycontrol.audit-logging`) for every risk-data read.

### 2.2 Scoring path: how a risk score actually gets produced

There is **no synchronous per-order scoring API**. Scoring happens in a batch:

```
controller.batch-scoring-controller (POST /system/batch-scoring)
  → service.batch-scoring-service
      1. loads every order (repository.order-repository)
      2. builds a 9-feature vector per order (shipment + customer-location join)
      3. skips an order whose feature fingerprint is unchanged since its last score
      4. calls class.ml-service-client.score() ONCE for the whole remaining batch
      → service.ml-inference-api (FastAPI POST /score)
          → class.scoring-engine.score_order()
              → model.adaboost-late-delivery-risk.predict_proba()
      5. persists one entity.risk-assessment row per successfully scored order
      6. evicts cache.orders-listing-cache
```

Two deliberately different failure modes are modeled as their own `FailureScenario` nodes:

- **Whole-batch failure** (`failurescenario.ml-service-unreachable`): if the ML service can't be
  reached at all, or returns a non-2xx, *nothing* is written — the previous cycle's scores stand.
- **Per-order failure** (`failurescenario.unseen-category-per-order`): if one order's categorical
  feature value was never seen during training, `scoring.py` raises `KeyError`, that order is
  simply omitted from the ML service's response, and the backend leaves it unscored that cycle —
  never a fabricated score.
- A third scenario, **no model loaded** (`failurescenario.model-not-loaded`), makes the ML service
  answer every `/score` and `/model-info` call with an honest `503 model_unavailable` rather than
  inventing a prediction.

### 2.3 Training path (offline, not part of the running app)

```
dataset.final-sample-csv
  → backgroundjob.train-model-script (scripts/ml/train_model.py)
      - fits target/one-hot encoders on the TRAIN FOLD ONLY (leakage-free, per ML-PIPELINE-001)
      - gives customerId an out-of-fold encoding
      → PRODUCES file.model-joblib, file.encoders-json
          → class.model-loader (loaded once, at ML-service startup)
```

`evaluator.data-drift-check-script` independently re-derives the same order/shipment/location
join `service.batch-scoring-service` uses, to compare live category frequencies against the
training distribution stored in `file.encoders-json`. The graph flags this duplication explicitly
(`RELATED_TO` edge, "not code-shared, could silently diverge") rather than hiding it.

## 3. Data flows

- **Write path:** `service.batch-scoring-service` is the only writer of `table.risk-assessment`.
- **Read path:** `service.order-service`, fronted by `cache.orders-listing-cache` (10s TTL,
  invalidated only by a successful batch run) on the backend, and a second, independent 10s cache
  inside `service.frontend-order-service` on the client. Two caches, one invalidation trigger each
  — see `interview.performance-caching`.
- **Feature snapshot:** `entity.risk-assessment.feature_snapshot` (JSONB) stores the exact 9
  feature values a score was computed from, purely so the next batch run can skip re-scoring an
  unchanged order — not for audit/debugging purposes.

## 4. External integrations

There are no third-party LLM, cloud AI, or external SaaS integrations in this repository — the
only "AI" present is the self-trained, self-hosted `model.adaboost-late-delivery-risk`. The graph
schema's LLM/EmbeddingModel/AIProvider/RAGPipeline node types are therefore intentionally unused
here; see `graph_schema.json` — the schema is shared across projects and this one simply has no
nodes of those types.

## 5. Storage architecture

PostgreSQL 16 (ADR-0003) is the single source of truth for application data. The ML service and
training scripts never write to it; `evaluator.data-drift-check-script` reads it directly
(read-only) purely for comparison. Model artifacts are file-based, not a model registry
(ADR-0007) — `artifacts/model.joblib` and `artifacts/encoders.json`, mounted **read-only** into
the ML-service container.

## 6. AI/ML architecture

- **Algorithm:** `algorithm.adaboost` (scikit-learn `AdaBoostClassifier`).
- **Serving boundary:** always a separate network call (ADR-0004) — the backend never loads or
  calls the model in-process.
- **Contract:** a fixed 9-feature vector (7 target-encoded fields in a fixed order, then two
  one-hot-encoded fields), enforced by strict (`extra="forbid"`) Pydantic schemas.
- **Consistency rule:** encoders are fit once (during training) and never refit at serving time.
- **Honesty over availability:** every failure mode above chooses to report nothing/fail loudly
  rather than fabricate a number.

## 7. Security architecture

| Control | Node id | Summary |
|---|---|---|
| Session auth | `securitycontrol.session-based-auth` | Every endpoint except 3 diagnostic routes. |
| CORS allow-list | `securitycontrol.cors-policy` | `ALLOWED_ORIGINS` env var, credentials allowed. |
| Rate limiting | `securitycontrol.rate-limiting` | Login-specific + general, IP/session-scoped. |
| Audit logging | `securitycontrol.audit-logging` | User + params + endpoint, never a quasi-identifier value, on every risk-data read. |
| Password hashing | `securitycontrol.bcrypt-password-encoding` | BCrypt via Spring Security. |

One explicit, documented trade-off: **CSRF protection is disabled**
(`tradeoff.csrf-disabled`) — the backend's own Javadoc calls this "a known simplification, not a
`SEC-THREATMODEL-001` decision," made to keep the JSON API usable from the Angular frontend
without inventing an unrequested token scheme, and flagged as needing revisiting before any real
deployment. The graph records this as a `TradeOff`, not as a hidden vulnerability — it is already
disclosed in the source.

## 8. Known gaps this graph surfaces (not invented, found while auditing)

- `limitation.frontend-tests-not-run-in-ci` — the CI workflow's `frontend-build` job runs
  `npm run build` only; the Angular Karma/Jasmine specs that exist in the repo are never executed
  by CI.
- `technicaldebt.docker-compose-comment-stale` — `docker-compose.yml`'s own header comment claims
  the ML-service and frontend containers have no Dockerfile yet; both now do.
- `limitation.batch-cadence-not-finalized` — `BATCH_SCORING_CADENCE_CRON` is plumbed through but
  explicitly marked TBD; there is no scheduler in this repository, only on-demand triggering.
- `limitation.risk-band-thresholds-not-calibrated` — the High/Medium/Low cut points are a
  documented first cut matching old stub data, not a calibrated business decision.

See `graph_validation_report.md` for the full validation pass and `interview_knowledge_map.md`
for how to turn all of the above into interview-ready talking points.
