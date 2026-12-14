# Project Knowledge Graph

An evidence-backed, typed knowledge graph of the Supply Chain Late-Delivery-Risk Prediction
project, plus a standalone interactive explorer for it.

```
project-knowledge-graph/
├── data/
│   ├── project_graph.json       # canonical graph: 140 nodes, 276 edges
│   ├── graph_schema.json        # node/relationship types, required fields, constraints
│   └── graph_statistics.json    # counts, distributions, connectivity checks
├── documentation/
│   ├── architecture.md              # human-readable walkthrough of the graph
│   ├── graph_explorer_spec.md       # the explorer's feature/behavior contract
│   ├── interview_knowledge_map.md   # interview topics -> graph nodes
│   └── graph_validation_report.md   # Phase-7 validation checklist results
├── scripts/
│   └── generate_graph.py        # the ONE source of the graph's nodes & edges
└── explorer/                    # React + TypeScript + Cytoscape.js app
```

## What this represents

Every node and edge in `data/project_graph.json` was authored from evidence read directly out of
this repository — a file path, a class/method name, an ADR, a CI workflow, a test file. Nothing
was scanned automatically and nothing was invented. Each node carries:

- `implementation_status` — one of `IMPLEMENTED`, `PARTIALLY_IMPLEMENTED`, `PLANNED`, `UNTESTED`,
  `LEGACY`, `DEPRECATED`, `UNVERIFIED`. See `documentation/graph_validation_report.md` for why
  each non-`IMPLEMENTED` node was marked that way.
- `evidence` — a real repository path (or `INFERRED_RATIONALE` for the handful of synthesized
  `InterviewTopic` nodes, which say so explicitly in their `notes`).
- `confidence` — `high` when a file was read in full and transcribed directly, `medium` where a
  component's existence/role is established but not every detail was independently re-verified.

See `documentation/architecture.md` for the full narrative, and
`documentation/interview_knowledge_map.md` to turn the graph into interview prep.

## Running the explorer

```powershell
cd project-knowledge-graph/explorer
npm install
npm run dev
```

Opens at `http://localhost:5173` (or the port Vite reports). It fetches
`explorer/public/project_graph.json` at load time — nothing else talks to a backend; this is a
fully static app. `npm run build` produces a static `dist/` you can host anywhere (it was verified
to build cleanly with `tsc -b && vite build`).

## Regenerating the graph

The graph is never hand-edited as JSON. To add, remove or change a node or relationship:

1. Edit `scripts/generate_graph.py` — add a `node(...)` or `edge(...)` call (or change an
   existing one), always with a real `source_files`/`evidence` path.
2. Run it:
   ```powershell
   python project-knowledge-graph/scripts/generate_graph.py
   ```
   This regenerates all three `data/*.json` files and runs `validate()`, which **raises an error
   and refuses to write output** if any edge references a missing node, any id is duplicated, any
   type/relationship/status isn't in the schema, or any node is missing evidence.
3. Copy the refreshed graph into the explorer's public folder so it picks up the change:
   ```powershell
   cp project-knowledge-graph/data/project_graph.json project-knowledge-graph/explorer/public/project_graph.json
   ```
4. Re-check `data/graph_statistics.json` for new disconnected nodes or cycles, and update
   `documentation/graph_validation_report.md`'s numbers if they changed.

## Validating the graph

`validate()` inside `generate_graph.py` runs automatically every time the script runs (step 2
above). `documentation/graph_validation_report.md` records the full Phase-7 checklist this
project's master prompt required (unique ids, no broken references, no invented paths, isolated
nodes, circular dependencies, etc.) and the warnings/recommended corrections that survived
validation without being silently dropped.

## Adding a new node or relationship type

Both `NODE_TYPES` and `RELATIONSHIP_TYPES` in `generate_graph.py` (mirrored into
`data/graph_schema.json`) are fixed vocabularies drawn from the master prompt's taxonomy. If a new
node genuinely doesn't fit any existing type, add it to `NODE_TYPES` (and to `CATEGORY_BY_TYPE`,
so it gets a category) rather than forcing it into an unrelated type — but prefer the existing 40
node types and 24 relationship types first; almost everything in a web application + ML service
fits one of them.

## How the graph stays synchronized with source code

It doesn't, automatically — this is a point-in-time audit, not a live introspection tool. Treat
`data/project_graph.json` the way you'd treat a dependency diagram drawn by hand: accurate as of
when `generate_graph.py` was last run against the repository, and worth re-running after any
architecturally significant change (a new service, a new ADR, a changed CI pipeline, a renamed/
removed class that the graph names by `source_symbols`). There is no CI job enforcing this; adding
one (e.g. failing CI if `git diff` shows a graph-referenced file was deleted) is a reasonable
follow-up but is not implemented here.

## Relationship to the existing in-app architecture graph

`src/frontend/.../understand-repository/architecture-graph.component.ts` already renders a
smaller, hand-curated Cytoscape graph (9 nodes, 13 edges) inside the running application itself.
This project does not replace or modify that component — it is represented here as
`component.architecture-graph`, and its curated edges were reused as seed evidence for several of
this graph's `module.*`-level relationships. This knowledge graph is deliberately a separate,
much more detailed, standalone tool for deep exploration, dependency tracing and interview
preparation — not a replacement for the in-app component's simpler orientation view.
