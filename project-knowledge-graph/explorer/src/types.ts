export interface GraphNode {
  id: string;
  name: string;
  type: string;
  category: string;
  description: string;
  implementation_status: string;
  source_files: string[];
  source_symbols: string[];
  technologies: string[];
  tags: string[];
  confidence: string;
  evidence: string;
  notes: string;
}

export interface GraphEdge {
  id: string;
  source: string;
  target: string;
  relationship: string;
  description: string;
  evidence: string;
  confidence: string;
  implementation_status: string;
}

export interface GraphData {
  schema_version: string;
  project: string;
  nodes: GraphNode[];
  edges: GraphEdge[];
}

export type Selection =
  | { kind: "node"; node: GraphNode }
  | { kind: "edge"; edge: GraphEdge }
  | null;

export const CATEGORY_COLORS: Record<string, string> = {
  project: "#172033",
  architecture: "#1263d6",
  data: "#b45309",
  "ai-ml": "#7c3aed",
  infrastructure: "#475569",
  engineering: "#b8860020",
};

export const CATEGORY_COLORS_FIXED: Record<string, string> = {
  project: "#172033",
  architecture: "#1263d6",
  data: "#b45309",
  "ai-ml": "#7c3aed",
  infrastructure: "#475569",
  engineering: "#a3760a",
};

export const VIEWS: { id: string; label: string; categories?: string[]; types?: string[] }[] = [
  { id: "all", label: "Complete System Map" },
  { id: "architecture", label: "Architecture View", categories: ["architecture", "project"] },
  {
    id: "dataflow",
    label: "Execution / Data Flow",
    types: ["Controller", "Service", "Repository", "ScoringEngine", "Database", "Table", "Entity", "MLModel"],
  },
  { id: "aiml", label: "AI / ML View", categories: ["ai-ml"], types: ["BackgroundJob", "Evaluator"] },
  { id: "data", label: "Data Architecture View", categories: ["data"] },
  {
    id: "security",
    label: "Security View",
    types: ["SecurityControl", "Middleware", "AuthenticationProvider", "TradeOff", "Guard"],
  },
  { id: "technology", label: "Technology Dependency View", types: ["Technology", "DesignDecision"] },
  {
    id: "risk",
    label: "Engineering Risk View",
    types: ["Limitation", "TechnicalDebt", "FailureScenario", "Test"],
  },
  { id: "interview", label: "Interview Preparation View", types: ["InterviewTopic"] },
];
