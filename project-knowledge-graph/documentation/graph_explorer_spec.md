# Graph Explorer — Specification

Describes `explorer/`, the standalone React + TypeScript + Cytoscape.js app that renders
`data/project_graph.json`. This spec is the contract between the canonical graph data and its
visualization; if a feature here isn't in the explorer yet, that's a bug in the explorer, not in
the data.

## Layout

```
┌─────────────────────────────────────────────────────────────────────────┐
│ Top bar: project name · schema version · node/edge counts · search ·    │
│          reset view · export                                            │
├───────────────┬───────────────────────────────────────┬─────────────────┤
│ Left sidebar  │         Center canvas (Cytoscape)       │ Right sidebar  │
│ - Views       │  - pan / zoom / drag                    │ (Inspector)    │
│ - Category    │  - click node/edge to select            │ - selected     │
│   filters     │  - double-click to expand neighbors      │   node/edge    │
│ - Status      │  - highlight incoming/outgoing/path      │   detail       │
│   filters     │                                          │ - empty state: │
│ - Stats panel │                                          │   "Select a    │
│               │                                          │   node"        │
└───────────────┴───────────────────────────────────────┴─────────────────┘
```

## Navigation (left sidebar)

Generated from the loaded graph, not hardcoded:

- **Views** — the nine named perspectives below (each sets a category/type filter preset).
- **By category** — one entry per distinct `node.category` value found in the data, with a live
  count (`project`, `architecture`, `data`, `ai-ml`, `infrastructure`, `engineering`).
- **By implementation status** — one entry per distinct `implementation_status` value found,
  with a live count.

## Search

Indexed client-side (built once on load) over: `name`, `description`, `source_files`,
`technologies`, `source_symbols`, `tags`, and (for `InterviewTopic` nodes) their own name. A
match focuses the canvas on that node, selects it (populating the inspector), and pans/zooms to
fit it and its immediate neighborhood.

## Filters

Combine with AND: category, node type, implementation status, and a free-text technology filter.
Filtering changes which elements are *rendered* (`cy.elements().filter(...)`); the in-memory
graph loaded from JSON is never mutated, so "Reset filters" always restores the complete graph —
satisfying Phase 7 check 15 (filters must not discard graph data).

## Node details (right sidebar, node selected)

Name, type, category, description, implementation-status badge, source files (clickable-looking
monospace list), source symbols, technologies, tags, confidence, evidence string, notes,
incoming relationships (grouped by relationship type, with the other node's name), outgoing
relationships (same), and — if any `RELATED_TO` edge from an `InterviewTopic` points at this node
— a reciprocal "Appears in interview topics" list.

## Edge details (right sidebar, edge selected)

Source node name → target node name, relationship type, description, evidence, confidence,
implementation status.

## Interaction behavior

- **Zoom / pan / drag**: native Cytoscape.
- **Fit to screen** / **Reset layout**: toolbar buttons.
- **Focus selected node**: centers and zooms to the selection.
- **Expand neighboring nodes**: reveals a selected node's immediate neighbors if they are
  currently hidden by a filter (adds them to the rendered set without clearing the filter).
- **Collapse neighboring nodes**: re-hides them.
- **Highlight incoming / outgoing dependencies**: colors edges of the chosen direction from the
  selected node; dims everything else.
- **Highlight complete paths**: "Path trace" mode — pick a start and end node; the explorer runs
  a breadth-first search over the *currently filtered* edge set and highlights the first shortest
  path found, or reports "no path under the current filters" if none exists. Only ever displays a
  path made of real edges — never a fabricated connection.

## Visualization rules

- Node fill color by category (project/architecture/data/ai-ml/infrastructure/engineering), from
  `styles/theme.ts` — see `dataviz`-style guidance: color is never the *only* signal, every node
  also carries its type as a label/shape cue.
- Border style by implementation status: solid (IMPLEMENTED), dashed
  (PARTIALLY_IMPLEMENTED/UNTESTED), dotted (PLANNED), muted/grey fill (LEGACY/DEPRECATED), and an
  amber warning ring (UNVERIFIED).
- Node size by type-tier: `Project` largest, `Module`/`Subsystem` next, everything else uniform —
  so the "complete system map" view reads as a hierarchy at a glance.
- Edge arrows always directed; edge color neutral grey at rest, accent color when highlighted,
  low-opacity grey when dimmed by a path/neighborhood highlight.
- Default layout: `cose` (force-directed) for ad hoc exploration; the nine predefined Views (see
  below) additionally set `breadthfirst` rooted at their anchor node(s) where that reads more
  clearly than force-directed.

## Performance expectations

- The full graph (140 nodes / 276 edges at last generation) renders and is fully interactive in a
  single `cytoscape()` call with no pagination needed — this scale does not require virtualization.
- Should the graph grow materially (the explorer does not hardcode the count), the spec's
  fallback is: default to a filtered view (e.g. the "Complete System Map" view, which starts at
  `Project`/`Module`/`Subsystem` only) rather than rendering every node unfiltered, and expand
  neighborhoods on demand rather than eagerly.
- Search indexing happens once per graph load, not per keystroke re-scan of raw node objects.
- Layout is recomputed only on explicit "Reset layout," on first load, and when a View is
  switched — never automatically on every filter change (filtering only shows/hides already
  laid-out elements).

## Predefined views

See `architecture.md` and the graph data itself for the node sets each view starts from; the
explorer implements all nine (`Complete System Map`, `Architecture`, `Execution/Data Flow`,
`AI/ML`, `Data Architecture`, `Security`, `Technology Dependency`, `Engineering Risk`,
`Interview Preparation`) as filter + layout presets, not as separate hardcoded graphs — every
view is a lens over the one `project_graph.json`.

## Export

- **Full graph JSON** — raw `project_graph.json`, unmodified, offered as a download.
- **Filtered subgraph JSON** — the currently rendered node/edge set, same schema.
- **Current visualization as PNG** — `cy.png()`; SVG export is a known limitation of the
  Cytoscape.js core (no built-in SVG exporter) and is therefore PNG-only in this version — this
  is documented here rather than silently omitted from Phase 4's checklist.
- **Selected node's dependency report as Markdown** — name, description, direct
  dependencies/dependents, and evidence, generated client-side from the in-memory graph.
