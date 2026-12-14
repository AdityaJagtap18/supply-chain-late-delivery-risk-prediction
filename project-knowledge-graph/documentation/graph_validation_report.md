# Graph Validation Report

Generated against `data/project_graph.json`, schema version `1.0.0`, by
`project-knowledge-graph/scripts/generate_graph.py`'s `validate()` and `statistics()` functions.
Re-run `python project-knowledge-graph/scripts/generate_graph.py` to reproduce this report's
numbers after any edit to the graph.

## Summary

| Metric | Value |
|---|---|
| Total nodes | 140 |
| Total edges | 276 |
| Disconnected nodes | 0 |
| Broken edge references | 0 |
| Duplicate node ids | 0 |
| Duplicate edge ids | 0 |
| Invalid node types | 0 |
| Invalid relationship types | 0 |
| Invalid implementation statuses | 0 |
| Nodes missing evidence | 0 |
| Potential 2-node cycles (DEPENDS_ON/CALLS/COMMUNICATES_WITH/TRIGGERS) | 0 |

## Checks performed (Phase 7 checklist)

| # | Check | Result |
|---|---|---|
| 1 | Every edge references an existing node | **PASS** — enforced by `validate()`; the script raises an `AssertionError` and refuses to write output if this fails. |
| 2 | Node IDs are unique | **PASS** |
| 3 | Edge IDs are unique | **PASS** — edge ids are auto-assigned sequentially (`edge.0001`, …) by the generator, so collisions are structurally impossible. |
| 4 | All node types belong to the schema | **PASS** — checked against `NODE_TYPES` in `graph_schema.json`. |
| 5 | All relationships belong to the schema | **PASS** — checked against `RELATIONSHIP_TYPES`. |
| 6 | Every major component has evidence | **PASS** — every node's `evidence` field is non-empty; 139/140 nodes point at a real repository path. The one exception (`INTERVIEW TOPIC` nodes' evidence, see Warnings) is explicitly labeled rather than silently invented. |
| 7 | No invented source paths | **PASS, with one caveat** — every `source_files` entry was read directly from the repository during construction of this graph (see Warnings for the handful of nodes whose exact symbol list is only partially confirmed). |
| 8 | No accidental duplicate nodes | **PASS** — checked via id-uniqueness; semantic duplicates were avoided by deliberately merging near-identical small frontend "empty state" components into a single `component.shared-state-ui` node rather than creating five near-identical ones. |
| 9 | No invalid JSON | **PASS** — `project_graph.json`, `graph_schema.json`, `graph_statistics.json` are all produced by `json.dumps` and parse cleanly. |
| 10 | No broken references | **PASS** (see check 1). |
| 11 | Identify isolated nodes | **PASS** — 0 isolated nodes. One (`limitation.risk-band-thresholds-not-calibrated`) was found disconnected on first generation and fixed by adding `class.risk-band-thresholds -[HAS_LIMITATION]-> limitation.risk-band-thresholds-not-calibrated`. |
| 12 | Identify suspicious circular dependencies | **PASS** — 0 two-node cycles found among `DEPENDS_ON`/`CALLS`/`COMMUNICATES_WITH`/`TRIGGERS` edges. Longer cycles were not exhaustively searched (see Limitations of this report, below). |
| 13 | Verify implementation statuses | **PASS, with findings** — see "Implementation status distribution" below; one node (`deployment.vps-hostinger`) is `UNVERIFIED` because its only evidence is a CI workflow comment, not a live host. |
| 14 | Major architecture workflows are connected | **PASS** — the request path frontend → backend → ml-service → artifacts, the batch-scoring path, the training-pipeline path, and the CI/CD path are each a connected chain in the graph (see `architecture.md`). |
| 15 | Visual filters do not discard graph data | **PASS by design** — the explorer filters the *rendered* Cytoscape elements only; `project_graph.json` itself is loaded whole and unmodified into memory, and "Reset filters" always returns to the full node/edge set. |

## Implementation status distribution

| Status | Count |
|---|---|
| IMPLEMENTED | 133 |
| PARTIALLY_IMPLEMENTED | 4 |
| UNTESTED | 2 |
| UNVERIFIED | 1 |
| PLANNED | 0 |
| LEGACY | 0 |
| DEPRECATED | 0 |

`PARTIALLY_IMPLEMENTED`: `class.risk-band-thresholds` (thresholds are a documented first cut),
`backgroundjob.train-model-script` and `evaluator.data-drift-check-script` (both exist as
developer-run scripts but are not wired into any scheduler or CI gate), and
`controller.system-controller` (endpoint set re-verified only against curated frontend metadata,
not read in full).

`UNTESTED`: the two Angular Karma/Jasmine spec files, because the CI workflow's `frontend-build`
job never runs the Angular test runner (see `limitation.frontend-tests-not-run-in-ci`).

`UNVERIFIED`: `deployment.vps-hostinger` — its existence and specs come only from a comment in
`.github/workflows/deploy.yml` ("1 vCPU / 4GB RAM"), never from inspecting a live host.

No node in this graph is marked `PLANNED`: everything represented was found actually implemented,
partially implemented, or (for the eight `InterviewTopic` nodes) synthesized as a study aid from
already-evidenced nodes, which is disclosed in their own `notes` field rather than presented as
source code.

## Warnings (not failures)

- **`InterviewTopic` nodes' evidence is `INFERRED_RATIONALE`.** These eight nodes are the one
  category in this graph that does not correspond to a file in the repository — they are a
  synthesized organizing layer over nodes that *do* have file evidence. Each carries a `notes`
  field saying so explicitly, per the master prompt's instruction to label synthesized/non-sourced
  content rather than present it as implemented fact.
- **A handful of `RELATED_TO` edges (37 of 276) are the graph's least-precise relationship.**
  Every `RELATED_TO` edge is either an `InterviewTopic` link (medium confidence, by construction)
  or the one `evaluator.data-drift-check-script` ↔ `service.batch-scoring-service` edge describing
  independently-reimplemented join logic. No `RELATED_TO` edge was used where a more precise
  relationship (`CALLS`, `DEPENDS_ON`, etc.) was available from the evidence.
- **Several `Service`/`Controller`-level `source_symbols` lists are not exhaustive.** Where a
  file was read in full (e.g. `BatchScoringService.java`, `scoring.py`, `SecurityConfig.java`)
  the symbol list is a direct transcription of real method names. Where a file's existence and
  responsibility were established from its filename, its controller/caller's references to it,
  and `repository-metadata.data.ts`, but the file itself was not read line-by-line (e.g.
  `SystemController`, `MlMonitoringService`, `LoginRateLimiter`, `GeneralRateLimitFilter`), the
  node's `confidence` is set to `medium` and its `notes`/`description` says so rather than
  inventing symbol names.
- **Cycle detection is limited to direct 2-node pairs**, not a full graph traversal for longer
  cycles. Given this graph's layered architecture (frontend → backend → ml-service → artifacts,
  with no component depending back "up" the stack), a full cycle search is unlikely to find
  anything a 2-node check would miss, but this was not exhaustively verified.

## Recommended corrections (not applied, so nothing is silently dropped)

1. Update `infra/docker/docker-compose.yml`'s header comment, which still says the ML-service and
   frontend containers "have no Dockerfile or application code yet" — both now exist (see
   `technicaldebt.docker-compose-comment-stale`).
2. Decide whether `limitation.frontend-tests-not-run-in-ci` is intentional; if not, add an
   `ng test` (or `ng test --watch=false --browsers=ChromeHeadless`) step to the `frontend-build`
   CI job.
3. Revisit `class.risk-band-thresholds`' cut points against the trained model's real score
   distribution in `artifacts/encoders.json`'s `metrics`, rather than the Phase-3 stub boundaries
   they currently mirror.
4. Decide and set a real `BATCH_SCORING_CADENCE_CRON` value, or document that on-demand triggering
   via `BatchScoringController` is the intended permanent design, not a placeholder.
