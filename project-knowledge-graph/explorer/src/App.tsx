import { useEffect, useMemo, useRef, useState } from "react";
import cytoscape, { Core } from "cytoscape";
import { GraphData, GraphNode, GraphEdge, Selection, CATEGORY_COLORS_FIXED, VIEWS } from "./types";

const STATUS_BORDER: Record<string, string> = {
  IMPLEMENTED: "solid",
  PARTIALLY_IMPLEMENTED: "dashed",
  UNTESTED: "dashed",
  PLANNED: "dotted",
  LEGACY: "solid",
  DEPRECATED: "dotted",
  UNVERIFIED: "solid",
};

export default function App() {
  const [graph, setGraph] = useState<GraphData | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [selection, setSelection] = useState<Selection>(null);
  const [search, setSearch] = useState("");
  const [showResults, setShowResults] = useState(false);
  const [activeView, setActiveView] = useState("all");
  const [categoryFilter, setCategoryFilter] = useState<string | null>(null);
  const [statusFilter, setStatusFilter] = useState<string | null>(null);

  const cyRef = useRef<Core | null>(null);
  const containerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    fetch("./project_graph.json")
      .then((r) => {
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        return r.json();
      })
      .then(setGraph)
      .catch((e) => setError(String(e)));
  }, []);

  const nodeById = useMemo(() => {
    const m = new Map<string, GraphNode>();
    graph?.nodes.forEach((n) => m.set(n.id, n));
    return m;
  }, [graph]);

  const incomingOf = useMemo(() => {
    const m = new Map<string, GraphEdge[]>();
    graph?.edges.forEach((e) => {
      if (!m.has(e.target)) m.set(e.target, []);
      m.get(e.target)!.push(e);
    });
    return m;
  }, [graph]);

  const outgoingOf = useMemo(() => {
    const m = new Map<string, GraphEdge[]>();
    graph?.edges.forEach((e) => {
      if (!m.has(e.source)) m.set(e.source, []);
      m.get(e.source)!.push(e);
    });
    return m;
  }, [graph]);

  const categories = useMemo(() => {
    const c = new Map<string, number>();
    graph?.nodes.forEach((n) => c.set(n.category, (c.get(n.category) ?? 0) + 1));
    return [...c.entries()].sort();
  }, [graph]);

  const statuses = useMemo(() => {
    const c = new Map<string, number>();
    graph?.nodes.forEach((n) => c.set(n.implementation_status, (c.get(n.implementation_status) ?? 0) + 1));
    return [...c.entries()].sort();
  }, [graph]);

  // Build Cytoscape once graph is loaded.
  useEffect(() => {
    if (!graph || !containerRef.current) return;

    const elements = [
      ...graph.nodes.map((n) => ({
        data: { id: n.id, label: n.name, type: n.type, category: n.category, status: n.implementation_status },
      })),
      ...graph.edges.map((e) => ({
        data: { id: e.id, source: e.source, target: e.target, label: e.relationship },
      })),
    ];

    const cy = cytoscape({
      container: containerRef.current,
      elements,
      style: [
        {
          selector: "node",
          style: {
            "background-color": (el: any) => CATEGORY_COLORS_FIXED[el.data("category")] ?? "#64748b",
            label: "data(label)",
            color: "#172033",
            "font-size": 9,
            "text-valign": "bottom",
            "text-margin-y": 5,
            width: (el: any) => (["Project", "Module", "Subsystem"].includes(el.data("type")) ? 46 : 22),
            height: (el: any) => (["Project", "Module", "Subsystem"].includes(el.data("type")) ? 46 : 22),
            "border-width": 2,
            "border-color": "#ffffff",
            "border-style": (el: any) => STATUS_BORDER[el.data("status")] ?? "solid",
          } as any,
        },
        {
          selector: "edge",
          style: {
            width: 1.2,
            "line-color": "#cbd3e0",
            "target-arrow-color": "#cbd3e0",
            "target-arrow-shape": "triangle",
            "curve-style": "bezier",
            "arrow-scale": 0.7,
            opacity: 0.55,
          },
        },
        { selector: ".dimmed", style: { opacity: 0.08 } },
        {
          selector: ".highlighted",
          style: { "line-color": "#1263d6", "target-arrow-color": "#1263d6", opacity: 1, width: 2 },
        },
        { selector: "node.hidden-filter", style: { display: "none" } },
        {
          selector: "node.selected-node",
          style: { "border-color": "#1263d6", "border-width": 4 },
        },
      ],
      layout: { name: "cose", animate: false, padding: 40 },
      minZoom: 0.05,
      maxZoom: 3,
      wheelSensitivity: 0.25,
    });
    cyRef.current = cy;

    cy.on("tap", "node", (evt) => {
      const n = graph.nodes.find((n) => n.id === evt.target.id());
      if (n) setSelection({ kind: "node", node: n });
      cy.elements().removeClass("highlighted dimmed selected-node");
      const nb = evt.target.closedNeighborhood();
      cy.elements().not(nb).addClass("dimmed");
      nb.edges().addClass("highlighted");
      evt.target.addClass("selected-node");
    });
    cy.on("tap", "edge", (evt) => {
      const e = graph.edges.find((e) => e.id === evt.target.id());
      if (e) setSelection({ kind: "edge", edge: e });
      cy.elements().removeClass("highlighted dimmed selected-node");
      cy.elements().not(evt.target).addClass("dimmed");
      evt.target.removeClass("dimmed").addClass("highlighted");
    });
    cy.on("tap", (evt) => {
      if (evt.target === cy) {
        setSelection(null);
        cy.elements().removeClass("highlighted dimmed selected-node");
      }
    });

    cy.fit(undefined, 30);
    return () => {
      cy.destroy();
    };
  }, [graph]);

  // Apply view/category/status filters by hiding elements (never mutates underlying data).
  useEffect(() => {
    const cy = cyRef.current;
    if (!cy || !graph) return;
    cy.elements().removeClass("highlighted dimmed selected-node");
    setSelection(null);
    const view = VIEWS.find((v) => v.id === activeView);
    cy.nodes().forEach((ele) => {
      const n = nodeById.get(ele.id());
      if (!n) return;
      let visible = true;
      if (view && view.id !== "all") {
        const catOk = !view.categories || view.categories.includes(n.category);
        const typeOk = !view.types || view.types.includes(n.type);
        visible = view.categories && view.types ? catOk || typeOk : catOk && typeOk;
      }
      if (visible && categoryFilter) visible = n.category === categoryFilter;
      if (visible && statusFilter) visible = n.implementation_status === statusFilter;
      ele.toggleClass("hidden-filter", !visible);
    });
    cy.edges().forEach((ele) => {
      const hidden = ele.source().hasClass("hidden-filter") || ele.target().hasClass("hidden-filter");
      ele.toggleClass("hidden-filter", hidden);
    });
    cy.layout({ name: "cose", animate: false, padding: 40 }).run();
  }, [activeView, categoryFilter, statusFilter, graph, nodeById]);

  const searchResults = useMemo(() => {
    if (!graph || search.trim().length < 2) return [];
    const q = search.toLowerCase();
    return graph.nodes
      .filter(
        (n) =>
          n.name.toLowerCase().includes(q) ||
          n.description.toLowerCase().includes(q) ||
          n.source_files.some((f) => f.toLowerCase().includes(q)) ||
          n.technologies.some((t) => t.toLowerCase().includes(q)) ||
          n.tags.some((t) => t.toLowerCase().includes(q)),
      )
      .slice(0, 20);
  }, [graph, search]);

  function focusNode(id: string) {
    const cy = cyRef.current;
    const n = nodeById.get(id);
    if (!cy || !n) return;
    const ele = cy.$id(id);
    cy.elements().removeClass("highlighted dimmed selected-node");
    const nb = ele.closedNeighborhood();
    cy.elements().not(nb).addClass("dimmed");
    nb.edges().addClass("highlighted");
    ele.addClass("selected-node");
    cy.animate({ fit: { eles: nb, padding: 60 } }, { duration: 300 });
    setSelection({ kind: "node", node: n });
    setShowResults(false);
    setSearch("");
  }

  function exportFullGraph() {
    if (!graph) return;
    downloadJson(graph, "project_graph.json");
  }

  function exportDependencyReport(n: GraphNode) {
    const inc = incomingOf.get(n.id) ?? [];
    const out = outgoingOf.get(n.id) ?? [];
    const lines = [
      `# ${n.name}`,
      "",
      n.description,
      "",
      `**Type:** ${n.type}  **Status:** ${n.implementation_status}  **Confidence:** ${n.confidence}`,
      "",
      `**Evidence:** \`${n.evidence}\``,
      "",
      "## Dependencies (outgoing)",
      ...out.map((e) => `- ${e.relationship} → ${nodeById.get(e.target)?.name ?? e.target} — ${e.description}`),
      "",
      "## Dependents (incoming)",
      ...inc.map((e) => `- ${nodeById.get(e.source)?.name ?? e.source} —[${e.relationship}]→ this — ${e.description}`),
    ];
    downloadText(lines.join("\n"), `${n.id}.md`);
  }

  if (error) return <div className="empty-hint">Failed to load project_graph.json: {error}</div>;
  if (!graph) return <div className="empty-hint">Loading graph…</div>;

  return (
    <div className="app">
      <div className="topbar">
        <h1>{graph.project}</h1>
        <span className="meta">
          schema v{graph.schema_version} · {graph.nodes.length} nodes · {graph.edges.length} relationships
        </span>
        <div style={{ position: "relative", flex: 1, display: "flex" }}>
          <input
            type="search"
            placeholder="Search nodes, files, technologies…"
            value={search}
            onChange={(e) => {
              setSearch(e.target.value);
              setShowResults(true);
            }}
            onFocus={() => setShowResults(true)}
          />
          {showResults && searchResults.length > 0 && (
            <div className="search-results">
              {searchResults.map((n) => (
                <div key={n.id} className="item" onClick={() => focusNode(n.id)}>
                  {n.name}
                  <small>
                    {n.type} · {n.id}
                  </small>
                </div>
              ))}
            </div>
          )}
        </div>
        <button
          onClick={() => {
            cyRef.current?.fit(undefined, 30);
          }}
        >
          Fit to Screen
        </button>
        <button
          onClick={() => {
            setActiveView("all");
            setCategoryFilter(null);
            setStatusFilter(null);
            setSelection(null);
            cyRef.current?.elements().removeClass("highlighted dimmed selected-node");
          }}
        >
          Reset View
        </button>
        <button onClick={exportFullGraph}>Export JSON</button>
        <button
          onClick={() => {
            const png = cyRef.current?.png({ full: true, scale: 2 });
            if (png) {
              const a = document.createElement("a");
              a.href = png;
              a.download = "knowledge-graph.png";
              a.click();
            }
          }}
        >
          Export PNG
        </button>
      </div>

      <div className="body">
        <div className="sidebar-left">
          <div className="section-title">Views</div>
          {VIEWS.map((v) => (
            <div
              key={v.id}
              className={"nav-item" + (activeView === v.id ? " active" : "")}
              onClick={() => setActiveView(v.id)}
            >
              <span>{v.label}</span>
            </div>
          ))}

          <div className="section-title">Category</div>
          <div
            className={"nav-item" + (categoryFilter === null ? " active" : "")}
            onClick={() => setCategoryFilter(null)}
          >
            <span>All</span>
          </div>
          {categories.map(([c, count]) => (
            <div
              key={c}
              className={"nav-item" + (categoryFilter === c ? " active" : "")}
              onClick={() => setCategoryFilter(categoryFilter === c ? null : c)}
            >
              <span>{c}</span>
              <span className="count">{count}</span>
            </div>
          ))}

          <div className="section-title">Implementation status</div>
          <div
            className={"nav-item" + (statusFilter === null ? " active" : "")}
            onClick={() => setStatusFilter(null)}
          >
            <span>All</span>
          </div>
          {statuses.map(([s, count]) => (
            <div
              key={s}
              className={"nav-item" + (statusFilter === s ? " active" : "")}
              onClick={() => setStatusFilter(statusFilter === s ? null : s)}
            >
              <span>{s}</span>
              <span className="count">{count}</span>
            </div>
          ))}
        </div>

        <div className="canvas-wrap">
          <div id="cy" ref={containerRef} />
        </div>

        <div className="sidebar-right">
          {selection === null && (
            <div className="empty-hint">
              Click a node or relationship to inspect it. Drag to pan, scroll to zoom, drag a node
              to reposition it.
            </div>
          )}
          {selection?.kind === "node" && (
            <NodeInspector
              node={selection.node}
              incoming={incomingOf.get(selection.node.id) ?? []}
              outgoing={outgoingOf.get(selection.node.id) ?? []}
              nodeById={nodeById}
              onFocus={focusNode}
              onExport={exportDependencyReport}
            />
          )}
          {selection?.kind === "edge" && (
            <EdgeInspector edge={selection.edge} nodeById={nodeById} onFocus={focusNode} />
          )}
        </div>
      </div>
    </div>
  );
}

function NodeInspector({
  node,
  incoming,
  outgoing,
  nodeById,
  onFocus,
  onExport,
}: {
  node: GraphNode;
  incoming: GraphEdge[];
  outgoing: GraphEdge[];
  nodeById: Map<string, GraphNode>;
  onFocus: (id: string) => void;
  onExport: (n: GraphNode) => void;
}) {
  const outByRel = groupBy(outgoing, (e) => e.relationship);
  const inByRel = groupBy(incoming, (e) => e.relationship);
  return (
    <div>
      <h3 style={{ marginBottom: 2 }}>{node.name}</h3>
      <div style={{ marginBottom: 8 }}>
        <span className={`badge ${node.implementation_status}`}>{node.implementation_status}</span>{" "}
        <span style={{ color: "#5b6678", fontSize: 12 }}>
          {node.type} · {node.category}
        </span>
      </div>
      <p style={{ fontSize: 13 }}>{node.description}</p>

      {node.source_files.length > 0 && (
        <div className="kv">
          <div className="k">Source files</div>
          <ul className="filelist">
            {node.source_files.map((f) => (
              <li key={f}>{f}</li>
            ))}
          </ul>
        </div>
      )}
      {node.source_symbols.length > 0 && (
        <div className="kv">
          <div className="k">Symbols</div>
          <div className="v">{node.source_symbols.map((s) => <code key={s}>{s}</code>)}</div>
        </div>
      )}
      {node.technologies.length > 0 && (
        <div className="kv">
          <div className="k">Technologies</div>
          <div className="v">{node.technologies.join(", ")}</div>
        </div>
      )}
      <div className="kv">
        <div className="k">Confidence / Evidence</div>
        <div className="v">
          {node.confidence} — <code>{node.evidence}</code>
        </div>
      </div>
      {node.notes && (
        <div className="kv">
          <div className="k">Notes</div>
          <div className="v">{node.notes}</div>
        </div>
      )}

      {Object.keys(outByRel).length > 0 && (
        <div className="kv">
          <div className="k">Outgoing relationships</div>
          {Object.entries(outByRel).map(([rel, edges]) => (
            <div className="rel-group" key={rel}>
              <div className="rel-type">{rel}</div>
              {edges.map((e) => (
                <span key={e.id} className="rel-link" onClick={() => onFocus(e.target)}>
                  → {nodeById.get(e.target)?.name ?? e.target}
                </span>
              ))}
            </div>
          ))}
        </div>
      )}
      {Object.keys(inByRel).length > 0 && (
        <div className="kv">
          <div className="k">Incoming relationships</div>
          {Object.entries(inByRel).map(([rel, edges]) => (
            <div className="rel-group" key={rel}>
              <div className="rel-type">{rel}</div>
              {edges.map((e) => (
                <span key={e.id} className="rel-link" onClick={() => onFocus(e.source)}>
                  ← {nodeById.get(e.source)?.name ?? e.source}
                </span>
              ))}
            </div>
          ))}
        </div>
      )}
      <button style={{ marginTop: 10 }} onClick={() => onExport(node)}>
        Export dependency report (.md)
      </button>
    </div>
  );
}

function EdgeInspector({
  edge,
  nodeById,
  onFocus,
}: {
  edge: GraphEdge;
  nodeById: Map<string, GraphNode>;
  onFocus: (id: string) => void;
}) {
  return (
    <div>
      <h3>
        <span className="rel-link" onClick={() => onFocus(edge.source)}>
          {nodeById.get(edge.source)?.name ?? edge.source}
        </span>{" "}
        → <span className="rel-link" onClick={() => onFocus(edge.target)}>
          {nodeById.get(edge.target)?.name ?? edge.target}
        </span>
      </h3>
      <div className="kv">
        <div className="k">Relationship</div>
        <div className="v">{edge.relationship}</div>
      </div>
      <p style={{ fontSize: 13 }}>{edge.description}</p>
      <div className="kv">
        <div className="k">Confidence / Evidence</div>
        <div className="v">
          {edge.confidence} — <code>{edge.evidence}</code>
        </div>
      </div>
      <div className="kv">
        <div className="k">Implementation status</div>
        <div className="v">
          <span className={`badge ${edge.implementation_status}`}>{edge.implementation_status}</span>
        </div>
      </div>
    </div>
  );
}

function groupBy<T>(arr: T[], key: (t: T) => string): Record<string, T[]> {
  const out: Record<string, T[]> = {};
  for (const item of arr) {
    const k = key(item);
    (out[k] ??= []).push(item);
  }
  return out;
}

function downloadJson(data: unknown, filename: string) {
  downloadText(JSON.stringify(data, null, 2), filename, "application/json");
}
function downloadText(text: string, filename: string, type = "text/markdown") {
  const blob = new Blob([text], { type });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}
