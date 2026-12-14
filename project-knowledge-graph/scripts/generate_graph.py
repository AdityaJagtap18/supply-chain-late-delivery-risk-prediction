#!/usr/bin/env python3
"""
Regenerates data/project_graph.json, data/graph_schema.json and data/graph_statistics.json
for the Supply Chain Late-Delivery-Risk project's knowledge graph.

This is the canonical source of the graph: nodes and edges are authored here, by hand, from
evidence read directly out of the repository (file paths, class/function names, ADRs, CI config).
Nothing here is scanned automatically and nothing is invented -- every node and edge carries an
`evidence` string naming the file (and symbol, where applicable) that justifies it. See
documentation/graph_validation_report.md for the checks this script's own validate() enforces,
and the top-level README.md for how to add a new node or relationship.

Usage:
    python project-knowledge-graph/scripts/generate_graph.py
"""
from __future__ import annotations

import json
from pathlib import Path

SCHEMA_VERSION = "1.0.0"
REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = Path(__file__).resolve().parents[1] / "data"

NODE_TYPES = {
    # A. Project
    "Project", "SubProject", "Module", "Subsystem",
    # B. Software architecture
    "Frontend", "Backend", "Service", "Controller", "API", "Middleware", "Component",
    "Function", "Class", "Repository", "Worker", "BackgroundJob", "Guard",
    # C. Data
    "Database", "Table", "Collection", "Entity", "DataModel", "File", "Storage", "Cache",
    "VectorStore", "Dataset",
    # D. AI/ML
    "LLM", "EmbeddingModel", "AIProvider", "MLModel", "Algorithm", "Prompt", "RAGPipeline",
    "Retriever", "Evaluator", "ScoringEngine", "VectorEmbedding",
    # E. Infrastructure
    "CloudService", "ExternalAPI", "Queue", "Container", "Deployment", "CIWorkflow",
    "MonitoringSystem", "AuthenticationProvider",
    # F. Engineering knowledge
    "Requirement", "DesignDecision", "Technology", "TradeOff", "FailureScenario",
    "SecurityControl", "Test", "Limitation", "TechnicalDebt", "InterviewTopic",
}

RELATIONSHIP_TYPES = {
    "CONTAINS", "IMPLEMENTS", "USES", "DEPENDS_ON", "CALLS", "COMMUNICATES_WITH",
    "READS_FROM", "WRITES_TO", "STORES_IN", "PRODUCES", "CONSUMES", "TRIGGERS",
    "AUTHENTICATES_WITH", "PROTECTED_BY", "EVALUATED_BY", "TESTED_BY", "CONFIGURED_BY",
    "JUSTIFIED_BY", "HAS_TRADEOFF", "HANDLES_FAILURE", "HAS_LIMITATION", "DOCUMENTED_IN",
    "IMPLEMENTED_IN", "RELATED_TO",
}

STATUSES = {
    "IMPLEMENTED", "PARTIALLY_IMPLEMENTED", "PLANNED", "UNTESTED", "LEGACY", "DEPRECATED",
    "UNVERIFIED",
}

CATEGORY_BY_TYPE = {
    "Project": "project", "SubProject": "project", "Module": "project", "Subsystem": "project",
    "Frontend": "architecture", "Backend": "architecture", "Service": "architecture",
    "Controller": "architecture", "API": "architecture", "Middleware": "architecture",
    "Component": "architecture", "Function": "architecture", "Class": "architecture",
    "Repository": "architecture", "Worker": "architecture", "BackgroundJob": "architecture",
    "Guard": "architecture",
    "Database": "data", "Table": "data", "Collection": "data", "Entity": "data",
    "DataModel": "data", "File": "data", "Storage": "data", "Cache": "data",
    "VectorStore": "data", "Dataset": "data",
    "LLM": "ai-ml", "EmbeddingModel": "ai-ml", "AIProvider": "ai-ml", "MLModel": "ai-ml",
    "Algorithm": "ai-ml", "Prompt": "ai-ml", "RAGPipeline": "ai-ml", "Retriever": "ai-ml",
    "Evaluator": "ai-ml", "ScoringEngine": "ai-ml", "VectorEmbedding": "ai-ml",
    "CloudService": "infrastructure", "ExternalAPI": "infrastructure", "Queue": "infrastructure",
    "Container": "infrastructure", "Deployment": "infrastructure", "CIWorkflow": "infrastructure",
    "MonitoringSystem": "infrastructure", "AuthenticationProvider": "infrastructure",
    "Requirement": "engineering", "DesignDecision": "engineering", "Technology": "engineering",
    "TradeOff": "engineering", "FailureScenario": "engineering", "SecurityControl": "engineering",
    "Test": "engineering", "Limitation": "engineering", "TechnicalDebt": "engineering",
    "InterviewTopic": "engineering",
}

nodes: list[dict] = []
edges: list[dict] = []
_edge_seq = 0


def node(id_, name, type_, description, status="IMPLEMENTED", source_files=None,
          source_symbols=None, technologies=None, tags=None, confidence="high",
          evidence=None, notes=""):
    assert type_ in NODE_TYPES, f"unknown node type {type_} on {id_}"
    assert status in STATUSES, f"unknown status {status} on {id_}"
    nodes.append({
        "id": id_,
        "name": name,
        "type": type_,
        "category": CATEGORY_BY_TYPE[type_],
        "description": description,
        "implementation_status": status,
        "source_files": source_files or [],
        "source_symbols": source_symbols or [],
        "technologies": technologies or [],
        "tags": tags or [],
        "confidence": confidence,
        "evidence": evidence or (source_files[0] if source_files else "INFERRED_RATIONALE"),
        "notes": notes,
    })
    return id_


def edge(source, target, relationship, description, evidence, confidence="high",
         status="IMPLEMENTED"):
    global _edge_seq
    assert relationship in RELATIONSHIP_TYPES, f"unknown relationship {relationship}"
    assert status in STATUSES, f"unknown status {status} on edge {source}->{target}"
    _edge_seq += 1
    edges.append({
        "id": f"edge.{_edge_seq:04d}",
        "source": source,
        "target": target,
        "relationship": relationship,
        "description": description,
        "evidence": evidence,
        "confidence": confidence,
        "implementation_status": status,
    })


# ---------------------------------------------------------------------------
# A. PROJECT NODES
# ---------------------------------------------------------------------------
node("project.supply-chain-optimization", "Supply Chain Late-Delivery-Risk Prediction", "Project",
     "Full-stack application (Angular + Spring Boot + FastAPI + PostgreSQL) that predicts the "
     "late-delivery risk of each order and surfaces it to an operations user through a risk "
     "dashboard. Built in tracked phases (see docs/implementation) from a PRD/ADR-driven process "
     "documented in docs/ and prompt-library/.",
     source_files=["README.md", "docs/PRD.md", "docs/TECHNICAL_DESIGN.md"],
     technologies=["Angular", "Spring Boot", "FastAPI", "PostgreSQL", "Docker"],
     tags=["root"], evidence="README.md")

node("module.frontend", "Frontend (Angular SPA)", "Module",
     "Angular 18 standalone-component single-page app. Authenticated UI for the risk dashboard, "
     "orders, batch scoring, ML monitoring, reports and settings.",
     source_files=["src/frontend"], technologies=["Angular 18", "TypeScript", "RxJS", "Nginx"],
     evidence="src/frontend/package.json")

node("module.backend", "Backend (Spring Boot API)", "Module",
     "Java 21 / Spring Boot 3.3.4 REST API. Owns authentication, order/risk data, and relays "
     "scoring requests to the ML service.",
     source_files=["src/backend"], technologies=["Spring Boot 3.3.4", "Java 21", "Spring Data JPA",
                                                  "Spring Security", "Spring Cache"],
     evidence="src/backend/pom.xml")

node("module.ml-service", "ML Service (FastAPI inference)", "Module",
     "Python 3.12 / FastAPI service that loads a trained AdaBoost model and encoders and serves "
     "late-delivery-risk predictions over its own HTTP API.",
     source_files=["src/ml-service"], technologies=["FastAPI", "Python 3.12", "scikit-learn",
                                                      "Pydantic"],
     evidence="src/ml-service/app/main.py")

node("module.database", "Database (PostgreSQL)", "Module",
     "PostgreSQL 16. Normalized schema for customers, orders, shipments and risk-assessment "
     "history, including a JSONB feature-snapshot column.",
     source_files=["scripts/db"], technologies=["PostgreSQL 16"],
     evidence="scripts/db/001_init_schema.sql")

node("module.infra", "Infrastructure & CI/CD", "Module",
     "Docker Compose orchestration (dev and prod) and the GitHub Actions workflow that tests, "
     "builds, pushes and deploys all three application images.",
     source_files=["infra/docker", ".github/workflows/deploy.yml"],
     technologies=["Docker", "Docker Compose", "GitHub Actions"],
     evidence="infra/docker/docker-compose.yml")

node("subsystem.training-pipeline", "Offline Training Pipeline", "Subsystem",
     "Developer-run scripts (scripts/ml) that train the model artifact and check for data drift. "
     "Not part of the always-on running application -- explicitly outside src/ml-service per "
     "ADR-0004/ADR-0007.",
     source_files=["scripts/ml"], technologies=["pandas", "scikit-learn", "joblib"],
     evidence="scripts/ml/train_model.py")

# ---------------------------------------------------------------------------
# B. BACKEND ARCHITECTURE NODES
# ---------------------------------------------------------------------------
node("controller.auth-controller", "AuthController", "Controller",
     "POST/DELETE /auth/sessions -- login and logout. Implements FR-034, SEC-THREATMODEL-001 "
     "REQ-INPUT-003 (body validation) and REQ-RATE-001 (login rate limiting).",
     source_files=["src/backend/src/main/java/com/supplychain/backend/auth/AuthController.java"],
     source_symbols=["AuthController.login", "AuthController.logout"],
     evidence="src/backend/src/main/java/com/supplychain/backend/auth/AuthController.java")

node("controller.order-controller", "OrderController", "Controller",
     "GET /orders, /orders/{id}, /orders/{id}/risk-assessments. Implements FR-032/FR-033, "
     "query-param enum validation (REQ-INPUT-001) and risk-assessment access audit logging "
     "(REQ-AUDIT-001/002/003).",
     source_files=["src/backend/src/main/java/com/supplychain/backend/orders/OrderController.java"],
     source_symbols=["OrderController.listOrders", "OrderController.getOrderDetail",
                      "OrderController.getRiskHistory"],
     evidence="src/backend/src/main/java/com/supplychain/backend/orders/OrderController.java")

node("controller.system-controller", "SystemController", "Controller",
     "System/model-info relay endpoints (model version, model info) consumed by the frontend's "
     "ML Monitoring and Settings pages.",
     source_files=["src/backend/src/main/java/com/supplychain/backend/orders/SystemController.java"],
     status="PARTIALLY_IMPLEMENTED", confidence="medium",
     evidence="src/backend/src/main/java/com/supplychain/backend/orders/SystemController.java",
     notes="Exact endpoint set not fully re-verified beyond the model-version/model-info relay "
           "named in repository-metadata.data.ts; treat endpoint list as UNVERIFIED in detail.")

node("controller.mlcheck-controller", "MlCheckController", "Controller",
     "GET /api/ml-check -- unauthenticated diagnostic endpoint that proves the backend can reach "
     "the ML service (Phase 1 target-flow check), via MlServiceClient.",
     source_files=["src/backend/src/main/java/com/supplychain/backend/mlcheck/MlCheckController.java"],
     evidence="src/backend/src/main/java/com/supplychain/backend/mlcheck/MlCheckController.java")

node("controller.batch-scoring-controller", "BatchScoringController", "Controller",
     "POST /system/batch-scoring -- triggers BatchScoringService.runBatch() and returns its "
     "result (scored/skipped counts).",
     source_files=["src/backend/src/main/java/com/supplychain/backend/scoring/BatchScoringController.java"],
     evidence="src/backend/src/main/java/com/supplychain/backend/scoring/BatchScoringController.java")

node("controller.ping-controller", "PingController", "Controller",
     "Phase-1 liveness endpoint (POST/GET /api/ping) proving a real PostgreSQL write/read "
     "round-trip through Spring Data JPA.",
     source_files=["src/backend/src/main/java/com/supplychain/backend/ping/PingController.java"],
     evidence="src/backend/src/main/java/com/supplychain/backend/ping/PingController.java")

node("service.order-service", "OrderService", "Service",
     "Backend service layer for order listing/detail/risk-history. Fronted by an in-memory "
     "Spring cache (CacheConfig) that OrderService itself evicts after a batch-scoring run.",
     source_files=["src/backend/src/main/java/com/supplychain/backend/orders/OrderService.java"],
     source_symbols=["OrderService.listOrders", "OrderService.getOrderDetail",
                      "OrderService.getRiskHistory", "OrderService.evictOrdersListingCache"],
     evidence="src/backend/src/main/java/com/supplychain/backend/scoring/BatchScoringService.java")

node("service.batch-scoring-service", "BatchScoringService", "Service",
     "FR-031's real batch-scoring job. Builds the 9-feature vector per scorable order, calls the "
     "ML service once for the whole batch, persists one risk_assessment row per successfully "
     "scored order, and skips orders whose features are unchanged since their last score "
     "(feature-snapshot fingerprinting).",
     source_files=["src/backend/src/main/java/com/supplychain/backend/scoring/BatchScoringService.java"],
     source_symbols=["BatchScoringService.runBatch", "BatchScoringService.buildFeatures",
                      "BatchScoringService.fingerprintOf", "BatchScoringService.isUnchangedSinceLastScore"],
     evidence="src/backend/src/main/java/com/supplychain/backend/scoring/BatchScoringService.java")

node("middleware.security-config", "SecurityConfig", "Middleware",
     "Spring Security filter chain (ADR-0005): session-based auth on every endpoint except "
     "/actuator/health, /api/ping and /api/ml-check; CORS restricted to ALLOWED_ORIGINS; CSRF "
     "explicitly disabled as a documented simplification, not a threat-model decision.",
     source_files=["src/backend/src/main/java/com/supplychain/backend/auth/SecurityConfig.java"],
     evidence="src/backend/src/main/java/com/supplychain/backend/auth/SecurityConfig.java")

node("middleware.rate-limit-filter", "GeneralRateLimitFilter", "Middleware",
     "SEC-THREATMODEL-001 REQ-RATE-002 -- a session/IP-scoped abuse check placed ahead of "
     "authentication, so it also covers the one unauthenticated endpoint group.",
     source_files=["src/backend/src/main/java/com/supplychain/backend/auth/GeneralRateLimitFilter.java"],
     confidence="medium",
     evidence="src/backend/src/main/java/com/supplychain/backend/auth/SecurityConfig.java")

node("class.login-rate-limiter", "LoginRateLimiter", "Class",
     "SEC-THREATMODEL-001 REQ-RATE-001 -- rate-limits login attempts, used by AuthController.",
     source_files=["src/backend/src/main/java/com/supplychain/backend/auth/LoginRateLimiter.java"],
     confidence="medium",
     evidence="src/backend/src/main/java/com/supplychain/backend/auth/AuthController.java")

node("class.ml-service-client", "MlServiceClient", "Class",
     "Backend-to-ML-service HTTP client (ADR-0004: always a separate network call, never "
     "in-process). Wraps POST /score and exposes model-info/health relays.",
     source_files=["src/backend/src/main/java/com/supplychain/backend/mlcheck/MlServiceClient.java"],
     source_symbols=["MlServiceClient.score"],
     evidence="src/backend/src/main/java/com/supplychain/backend/mlcheck/MlServiceClient.java")

node("class.risk-band-thresholds", "RiskBandThresholds", "Class",
     "Risk-score -> risk-band thresholding (High >= 0.70, Medium >= 0.40, else Low). An "
     "implementation-time decision, explicitly flagged in its own Javadoc as a first cut, not "
     "calibrated against a false-positive/false-negative cost analysis.",
     source_files=["src/backend/src/main/java/com/supplychain/backend/scoring/RiskBandThresholds.java"],
     source_symbols=["RiskBandThresholds.bandFor"], status="PARTIALLY_IMPLEMENTED",
     evidence="src/backend/src/main/java/com/supplychain/backend/scoring/RiskBandThresholds.java")

node("class.cache-config", "CacheConfig", "Class",
     "Defines the 'ordersListing' in-memory ConcurrentMapCacheManager cache. Postgres stays "
     "authoritative; the one invalidation rule is an explicit evict after batch scoring. Redis "
     "(the spec's optional next layer) is deliberately not introduced.",
     source_files=["src/backend/src/main/java/com/supplychain/backend/scoring/CacheConfig.java"],
     evidence="src/backend/src/main/java/com/supplychain/backend/scoring/CacheConfig.java")

node("class.app-user-details-service", "AppUserDetailsService", "Class",
     "Spring Security UserDetailsService implementation backing session authentication, reading "
     "credentials via AppUserRepository.",
     source_files=["src/backend/src/main/java/com/supplychain/backend/auth/AppUserDetailsService.java"],
     confidence="medium",
     evidence="src/backend/src/main/java/com/supplychain/backend/auth/AppUserDetailsService.java")

for rid, label, entity_file in [
    ("repository.order-repository", "OrderRepository", "domain/OrderRepository.java"),
    ("repository.customer-repository", "CustomerRepository", "domain/CustomerRepository.java"),
    ("repository.customer-location-repository", "CustomerLocationRepository",
     "domain/CustomerLocationRepository.java"),
    ("repository.shipment-repository", "ShipmentRepository", "domain/ShipmentRepository.java"),
    ("repository.risk-assessment-repository", "RiskAssessmentRepository",
     "domain/RiskAssessmentRepository.java"),
    ("repository.app-user-repository", "AppUserRepository", "auth/AppUserRepository.java"),
    ("repository.ping-repository", "PingRepository", "ping/PingRepository.java"),
]:
    node(rid, label, "Repository", f"Spring Data JPA repository: {label}.",
         source_files=[f"src/backend/src/main/java/com/supplychain/backend/{entity_file}"],
         evidence=f"src/backend/src/main/java/com/supplychain/backend/{entity_file}")

# ---------------------------------------------------------------------------
# C. DATA NODES: entities, tables, files, dataset, cache
# ---------------------------------------------------------------------------
for eid, label, table, desc in [
    ("entity.order", "Order", "order",
     "Maps to the `order` table, including payment_type (feeds the ML feature boundary)."),
    ("entity.customer", "Customer", "customer", "Customer identity referenced by Order."),
    ("entity.customer-location", "CustomerLocation", "customer_location",
     "Customer city/zipcode used as ML features."),
    ("entity.shipment", "Shipment", "shipment", "Shipping mode used as an ML feature."),
    ("entity.risk-assessment", "RiskAssessment", "risk_assessment",
     "One row per scoring event: model_version, risk_score, risk_band, scored_at, and a JSONB "
     "feature_snapshot used for change-detection fingerprinting."),
    ("entity.app-user", "AppUser", "app_user", "Login identity; credential_reference is a "
     "BCrypt hash."),
    ("entity.ping-record", "PingRecord", "ping", "Phase-1 liveness round-trip record."),
]:
    node(eid, label, "Entity", desc,
         source_files=[f"src/backend/src/main/java/com/supplychain/backend/domain/{label}.java"
                       if label not in ("AppUser",) else
                       "src/backend/src/main/java/com/supplychain/backend/auth/AppUser.java"],
         evidence="scripts/db/001_init_schema.sql")

node("database.postgresql", "PostgreSQL Database", "Database",
     "PostgreSQL 16, selected in ADR-0003. Accessed exclusively by the backend via Spring Data "
     "JPA; the ML service and training scripts never write to it directly (training reads a CSV; "
     "the drift-check script reads it directly for comparison only).",
     source_files=["scripts/db/001_init_schema.sql"], technologies=["PostgreSQL 16"],
     evidence="docs/decisions/ADR-0003-database-selection.md")

for tid, label, desc in [
    ("table.order", "order", "Orders table; order_status constrained to COMPLETE/"
     "PENDING_PAYMENT/PROCESSING/CLOSED."),
    ("table.customer", "customer", "Customers table."),
    ("table.customer-location", "customer_location", "Customer city/zipcode table."),
    ("table.shipment", "shipment", "Shipments table (shipping_mode)."),
    ("table.risk-assessment", "risk_assessment", "Risk-assessment history, incl. JSONB "
     "feature_snapshot column."),
    ("table.app-user", "app_user", "App user credentials table."),
    ("table.ping", "ping", "Liveness-check table."),
]:
    node(tid, label, "Table", desc, source_files=["scripts/db/001_init_schema.sql"],
         evidence="scripts/db/001_init_schema.sql")

node("file.model-joblib", "artifacts/model.joblib", "File",
     "Serialized trained AdaBoostClassifier, loaded read-only by the ML service and by nothing "
     "else. Produced by scripts/ml/train_model.py; file-based storage per ADR-0007.",
     source_files=["artifacts/model.joblib"], evidence="docs/decisions/ADR-0007-model-storage-and-versioning.md")

node("file.encoders-json", "artifacts/encoders.json", "File",
     "Target-encoding maps, dummy-encoding columns, training metrics, category frequencies and "
     "library versions -- everything the ML service and the drift-check script need besides the "
     "model weights themselves.",
     source_files=["artifacts/encoders.json"], evidence="src/ml-service/app/model_loader.py")

node("dataset.final-sample-csv", "final_sample.csv", "Dataset",
     "Source CSV the offline training pipeline reads (scripts/ml/train_model.py's SOURCE_CSV). "
     "Not read by the running application at request time.",
     source_files=["final_sample.csv"], confidence="medium",
     evidence="scripts/ml/train_model.py")

node("cache.orders-listing-cache", "ordersListing cache", "Cache",
     "In-memory ConcurrentMapCacheManager cache in front of OrderService#listOrders's N+1 "
     "repository reads; Postgres remains authoritative.",
     source_files=["src/backend/src/main/java/com/supplychain/backend/scoring/CacheConfig.java"],
     evidence="src/backend/src/main/java/com/supplychain/backend/scoring/CacheConfig.java")

# ---------------------------------------------------------------------------
# D. AI/ML NODES
# ---------------------------------------------------------------------------
node("service.ml-inference-api", "ML Inference API (FastAPI app)", "Service",
     "FastAPI app (main.py): GET /health, GET /model-info, POST /score. Loads artifacts once at "
     "startup (lifespan) and reports model_unavailable (503) rather than fabricate a prediction "
     "if no model is loaded.",
     source_files=["src/ml-service/app/main.py"],
     source_symbols=["health", "model_info", "score", "lifespan"],
     evidence="src/ml-service/app/main.py")

node("class.model-loader", "model_loader.py", "Class",
     "Loads the trained model and its encoders/metrics from the artifacts directory at startup.",
     source_files=["src/ml-service/app/model_loader.py"],
     source_symbols=["load_artifacts", "ModelArtifacts"],
     evidence="src/ml-service/app/model_loader.py")

node("class.scoring-engine", "scoring.py (feature + scoring logic)", "ScoringEngine",
     "Builds the fixed-order feature vector (7 target-encoded fields + one-hot type/shippingMode) "
     "and calls the loaded model's predict_proba. Raises KeyError (not a fabricated default) on "
     "an unseen non-customerId category.",
     source_files=["src/ml-service/app/scoring.py"],
     source_symbols=["build_feature_vector", "score_order"],
     evidence="src/ml-service/app/scoring.py")

node("model.adaboost-late-delivery-risk", "Late-Delivery-Risk AdaBoost Model", "MLModel",
     "Binary classifier predicting late-delivery risk, trained by scripts/ml/train_model.py and "
     "served via predict_proba's positive-class probability.",
     source_files=["scripts/ml/train_model.py", "artifacts/model.joblib"],
     technologies=["scikit-learn", "AdaBoostClassifier"],
     evidence="scripts/ml/train_model.py")

node("algorithm.adaboost", "AdaBoost", "Algorithm",
     "scikit-learn AdaBoostClassifier -- the modeling algorithm selected for this prediction task.",
     technologies=["scikit-learn"], confidence="medium",
     evidence="scripts/ml/train_model.py")

node("backgroundjob.train-model-script", "train_model.py", "BackgroundJob",
     "Offline, developer-run training pipeline (not scheduled, not part of the running app). "
     "Fits target/one-hot encoders on the train fold only and gives customerId an out-of-fold "
     "encoding, reproducing ML-PIPELINE-001's leakage-free methodology. Writes model.joblib and "
     "encoders.json.",
     source_files=["scripts/ml/train_model.py"], status="PARTIALLY_IMPLEMENTED",
     notes="Manual CLI script, not automated/scheduled; BATCH_SCORING_CADENCE_CRON in "
           "docker-compose.yml is explicitly marked TBD, so there is no evidence of any "
           "scheduled retraining or scoring cadence in this repository.",
     evidence="scripts/ml/train_model.py")

node("evaluator.data-drift-check-script", "data_drift_check.py", "Evaluator",
     "Standalone script comparing live batch-scoring input category frequencies against the "
     "training distribution stored in encoders.json's categoryFrequencies, using total variation "
     "distance per field. A smoke test, not a wired CI gate -- its drift threshold is explicitly "
     "an illustrative placeholder.",
     source_files=["scripts/ml/data_drift_check.py"], status="PARTIALLY_IMPLEMENTED",
     notes="Not invoked by CI or any scheduler in this repository; run manually.",
     evidence="scripts/ml/data_drift_check.py")

# ---------------------------------------------------------------------------
# E. FRONTEND NODES
# ---------------------------------------------------------------------------
node("component.app-shell", "AppShellComponent", "Component",
     "Authenticated-route layout: sidebar + top bar + router outlet.",
     source_files=["src/frontend/src/app/shell/app-shell.component.ts"],
     evidence="src/frontend/src/app/shell/app-shell.component.ts")
node("component.sidebar-navigation", "SidebarNavigationComponent", "Component",
     "Left navigation between the app's pages.",
     source_files=["src/frontend/src/app/shell/sidebar-navigation.component.ts"],
     evidence="src/frontend/src/app/shell/sidebar-navigation.component.ts")
node("component.top-navigation", "TopNavigationComponent", "Component", "Top app bar.",
     source_files=["src/frontend/src/app/shell/top-navigation.component.ts"],
     evidence="src/frontend/src/app/shell/top-navigation.component.ts")
node("component.login", "LoginComponent", "Component", "Login form; calls AuthService.",
     source_files=["src/frontend/src/app/login/login.component.ts"],
     evidence="src/frontend/src/app/login/login.component.ts")
node("component.risk-dashboard-page", "RiskDashboardPageComponent", "Component",
     "Late Delivery Risk dashboard: KPI cards, risk distribution chart and the order risk table.",
     source_files=["src/frontend/src/app/risk-dashboard/risk-dashboard-page.component.ts"],
     evidence="src/frontend/src/app/risk-dashboard/risk-dashboard-page.component.ts")
node("component.order-risk-table", "OrderRiskTableComponent", "Component",
     "Risk-banded order table used on the dashboard.",
     source_files=["src/frontend/src/app/risk-dashboard/order-risk-table.component.ts"],
     evidence="src/frontend/src/app/risk-dashboard/order-risk-table.component.ts")
node("component.risk-kpi-card", "RiskKpiCardComponent", "Component", "Dashboard KPI tile.",
     source_files=["src/frontend/src/app/risk-dashboard/risk-kpi-card.component.ts"],
     evidence="src/frontend/src/app/risk-dashboard/risk-kpi-card.component.ts")
node("component.risk-distribution-chart", "RiskDistributionChartComponent", "Component",
     "Chart of orders by risk band.",
     source_files=["src/frontend/src/app/risk-dashboard/risk-distribution-chart.component.ts"],
     evidence="src/frontend/src/app/risk-dashboard/risk-distribution-chart.component.ts")
node("component.orders-page", "OrdersPageComponent", "Component", "Orders list page.",
     source_files=["src/frontend/src/app/orders/orders-page.component.ts"],
     evidence="src/frontend/src/app/orders/orders-page.component.ts")
node("component.orders-table", "OrdersTableComponent", "Component", "Orders table widget.",
     source_files=["src/frontend/src/app/orders/orders-table.component.ts"],
     evidence="src/frontend/src/app/orders/orders-table.component.ts")
node("component.risk-detail", "RiskDetailComponent", "Component",
     "Single order's detail + risk-assessment history view.",
     source_files=["src/frontend/src/app/risk-detail/risk-detail.component.ts"],
     evidence="src/frontend/src/app/risk-detail/risk-detail.component.ts")
node("component.batch-scoring-page", "BatchScoringPageComponent", "Component",
     "Triggers POST /system/batch-scoring and shows the result.",
     source_files=["src/frontend/src/app/batch-scoring/batch-scoring-page.component.ts"],
     evidence="src/frontend/src/app/batch-scoring/batch-scoring-page.component.ts")
node("component.ml-monitoring-page", "MlMonitoringPageComponent", "Component",
     "Model info and data-drift monitoring page.",
     source_files=["src/frontend/src/app/ml-monitoring/ml-monitoring-page.component.ts"],
     evidence="src/frontend/src/app/ml-monitoring/ml-monitoring-page.component.ts")
node("component.reports-page", "ReportsPageComponent", "Component", "Reporting page.",
     source_files=["src/frontend/src/app/reports/reports-page.component.ts"],
     evidence="src/frontend/src/app/reports/reports-page.component.ts")
node("component.category-risk-breakdown", "CategoryRiskBreakdownComponent", "Component",
     "Risk breakdown-by-category widget used on the Reports page.",
     source_files=["src/frontend/src/app/reports/category-risk-breakdown.component.ts"],
     evidence="src/frontend/src/app/reports/category-risk-breakdown.component.ts")
node("component.settings-page", "SettingsPageComponent", "Component",
     "Account and system-status settings page.",
     source_files=["src/frontend/src/app/settings/settings-page.component.ts"],
     evidence="src/frontend/src/app/settings/settings-page.component.ts")
node("component.patch-notes-page", "PatchNotesPageComponent", "Component",
     "Renders release-notes.data.ts as a changelog page.",
     source_files=["src/frontend/src/app/patch-notes/patch-notes-page.component.ts"],
     evidence="src/frontend/src/app/patch-notes/patch-notes-page.component.ts")
node("component.understand-repository-page", "UnderstandRepositoryPageComponent", "Component",
     "'Understand this repository' page: tech stack, directory structure and the architecture "
     "graph, all from curated repository-metadata.data.ts.",
     source_files=["src/frontend/src/app/understand-repository/understand-repository-page.component.ts"],
     evidence="src/frontend/src/app/understand-repository/understand-repository-page.component.ts")
node("component.repository-explorer", "RepositoryExplorerComponent", "Component",
     "Renders the curated REPOSITORY_STRUCTURE / TECH_STACK tables.",
     source_files=["src/frontend/src/app/understand-repository/repository-explorer.component.ts"],
     evidence="src/frontend/src/app/understand-repository/repository-explorer.component.ts")
node("component.architecture-graph", "ArchitectureGraphComponent", "Component",
     "Existing, smaller Cytoscape.js graph (9 curated nodes/13 edges from "
     "repository-metadata.data.ts) embedded in the app itself. This project's knowledge-graph "
     "explorer is a separate, much more detailed standalone tool -- it does not replace this "
     "component, and this component's curated edges were reused as seed evidence for the richer "
     "graph.",
     source_files=["src/frontend/src/app/understand-repository/architecture-graph.component.ts",
                   "src/frontend/src/app/shared/repository-metadata.data.ts"],
     technologies=["Cytoscape.js"],
     evidence="src/frontend/src/app/understand-repository/architecture-graph.component.ts")
node("component.risk-level-badge", "RiskLevelBadgeComponent", "Component",
     "Colored High/Medium/Low badge; has a Karma/Jasmine spec.",
     source_files=["src/frontend/src/app/shared/risk-level-badge.component.ts"],
     evidence="src/frontend/src/app/shared/risk-level-badge.component.spec.ts")
node("component.shared-state-ui", "Shared state/empty-state UI primitives", "Component",
     "Grouped node for small shared presentational pieces: PageHeaderComponent, "
     "UnavailableNoticeComponent, StateViewsComponent, RiskTrendUnavailableComponent and "
     "BatchRunHistoryUnavailableComponent -- the app's consistent pattern for loading/empty/"
     "unavailable states.",
     source_files=["src/frontend/src/app/shared/page-header.component.ts",
                   "src/frontend/src/app/shared/unavailable-notice.component.ts",
                   "src/frontend/src/app/shared/state-views.component.ts",
                   "src/frontend/src/app/risk-dashboard/risk-trend-unavailable.component.ts",
                   "src/frontend/src/app/batch-scoring/batch-run-history-unavailable.component.ts"],
     evidence="src/frontend/src/app/shared/state-views.component.ts")

node("service.frontend-auth-service", "AuthService (frontend)", "Service",
     "Calls POST/DELETE /auth/sessions; holds the current-session state the AuthGuard checks.",
     source_files=["src/frontend/src/app/services/auth.service.ts"],
     evidence="src/frontend/src/app/services/auth.service.ts")
node("service.frontend-order-service", "OrderService (frontend)", "Service",
     "Calls GET /orders, /orders/{id}, /orders/{id}/risk-assessments and POST "
     "/system/batch-scoring. Adds a 10s client-side listing cache, invalidated only when "
     "triggerBatchScoring() succeeds.",
     source_files=["src/frontend/src/app/services/order.service.ts"],
     source_symbols=["listOrders", "getOrderDetail", "getRiskHistory", "triggerBatchScoring"],
     evidence="src/frontend/src/app/services/order.service.ts")
node("service.frontend-ml-monitoring-service", "MlMonitoringService (frontend)", "Service",
     "Calls the backend's model-info/system relays for the ML Monitoring page.",
     source_files=["src/frontend/src/app/services/ml-monitoring.service.ts"],
     confidence="medium",
     evidence="src/frontend/src/app/services/ml-monitoring.service.ts")
node("guard.auth-guard", "authGuard", "Guard",
     "Angular route guard redirecting unauthenticated users away from protected routes.",
     source_files=["src/frontend/src/app/auth.guard.ts"],
     evidence="src/frontend/src/app/auth.guard.ts")
node("function.data-drift-util", "data-drift.util.ts", "Function",
     "Frontend-side helper functions supporting the ML Monitoring page's drift display.",
     source_files=["src/frontend/src/app/ml-monitoring/data-drift.util.ts"],
     confidence="medium",
     evidence="src/frontend/src/app/ml-monitoring/data-drift.util.ts")

# ---------------------------------------------------------------------------
# E. INFRASTRUCTURE NODES
# ---------------------------------------------------------------------------
node("ciworkflow.github-actions-deploy", "CI/CD (deploy.yml)", "CIWorkflow",
     "On push/PR to main: backend-tests (mvn test), ml-service-tests (pytest), frontend-build "
     "(npm run build only -- no `ng test` step). On push to main only: build-and-push (Docker "
     "images to GHCR) then deploy (SSH into the Hostinger VPS and `docker compose up -d` with "
     "pre-built images -- the VPS never runs `docker build`).",
     source_files=[".github/workflows/deploy.yml"],
     evidence=".github/workflows/deploy.yml")
node("deployment.docker-compose-dev", "docker-compose.yml (dev)", "Deployment",
     "Local development orchestration for postgres, ml-service, backend and frontend. Its own "
     "header comment (dated 2026-11-03) is stale: it says ml-service/frontend 'have no Dockerfile "
     "or application code yet', which is no longer true -- both now have Dockerfiles and code.",
     source_files=["infra/docker/docker-compose.yml"],
     evidence="infra/docker/docker-compose.yml")
node("deployment.docker-compose-prod", "docker-compose.prod.yml", "Deployment",
     "Production compose file, pulled (not built) on the VPS and brought up with "
     "`docker compose up -d` by the CI workflow's deploy job.",
     source_files=["infra/docker/docker-compose.prod.yml"], confidence="medium",
     evidence=".github/workflows/deploy.yml")
node("deployment.vps-hostinger", "Hostinger VPS", "Deployment",
     "1 vCPU / 4GB RAM VPS that only pulls pre-built GHCR images and runs docker compose -- it "
     "never builds images itself, per the CI workflow's own comment.",
     status="UNVERIFIED", confidence="medium",
     notes="Existence and specs are only known from the CI workflow's comment, not independently "
           "verified against a live host.",
     evidence=".github/workflows/deploy.yml")
for cid, label, ctx in [
    ("container.frontend-image", "frontend Docker image", "src/frontend"),
    ("container.backend-image", "backend Docker image", "src/backend"),
    ("container.ml-service-image", "ml-service Docker image", "src/ml-service"),
]:
    node(cid, label, "Container", f"Multi-stage Docker image built from {ctx}, pushed to "
         f"ghcr.io/adityajagtap18/supply-chain-late-delivery-risk-prediction-* by the CI "
         f"workflow's build-and-push job.",
         source_files=[f"{ctx}/Dockerfile"], evidence=".github/workflows/deploy.yml")
node("authenticationprovider.spring-security-session", "Spring Security (session auth)",
     "AuthenticationProvider",
     "Session-cookie authentication via Spring Security's AuthenticationManager + "
     "AppUserDetailsService + BCryptPasswordEncoder, selected in ADR-0005.",
     source_files=["src/backend/src/main/java/com/supplychain/backend/auth/SecurityConfig.java"],
     evidence="docs/decisions/ADR-0005-authentication-strategy.md")

# ---------------------------------------------------------------------------
# F. ENGINEERING KNOWLEDGE NODES
# ---------------------------------------------------------------------------
for did, title, afile in [
    ("decision.adr-0001-frontend-framework", "ADR-0001: Frontend Framework Selection",
     "docs/decisions/ADR-0001-frontend-framework.md"),
    ("decision.adr-0002-backend-framework", "ADR-0002: Backend Framework Selection",
     "docs/decisions/ADR-0002-backend-framework.md"),
    ("decision.adr-0003-database-selection", "ADR-0003: Database Selection",
     "docs/decisions/ADR-0003-database-selection.md"),
    ("decision.adr-0004-ml-inference-architecture", "ADR-0004: ML Inference Architecture",
     "docs/decisions/ADR-0004-ml-inference-architecture.md"),
    ("decision.adr-0005-authentication-strategy", "ADR-0005: Authentication Strategy",
     "docs/decisions/ADR-0005-authentication-strategy.md"),
    ("decision.adr-0006-deployment-architecture", "ADR-0006: Deployment Architecture",
     "docs/decisions/ADR-0006-deployment-architecture.md"),
    ("decision.adr-0007-model-storage-versioning", "ADR-0007: Model Storage and Versioning",
     "docs/decisions/ADR-0007-model-storage-and-versioning.md"),
]:
    node(did, title, "DesignDecision", f"Accepted architecture decision record. {title}.",
         source_files=[afile], evidence=afile)

for tid, label, desc in [
    ("technology.angular-18", "Angular 18", "Frontend framework (ADR-0001)."),
    ("technology.spring-boot-3", "Spring Boot 3.3.4 / Java 21", "Backend framework (ADR-0002)."),
    ("technology.fastapi", "FastAPI", "ML service framework (ADR-0004)."),
    ("technology.postgresql-16", "PostgreSQL 16", "Database (ADR-0003)."),
    ("technology.docker-compose", "Docker / Docker Compose", "Deployment orchestration (ADR-0006)."),
    ("technology.scikit-learn-adaboost", "scikit-learn AdaBoostClassifier",
     "Modeling library/algorithm (ADR-0007)."),
]:
    node(tid, label, "Technology", desc, evidence="docs/decisions/")

node("securitycontrol.session-based-auth", "Session-based authentication", "SecurityControl",
     "Spring Security session cookie auth enforced on every endpoint except the three "
     "diagnostic/health routes (ADR-0005).",
     evidence="src/backend/src/main/java/com/supplychain/backend/auth/SecurityConfig.java")
node("securitycontrol.cors-policy", "CORS allow-list", "SecurityControl",
     "Allowed origins restricted via the ALLOWED_ORIGINS env var; credentials allowed, methods "
     "limited to GET/POST/DELETE.",
     evidence="src/backend/src/main/java/com/supplychain/backend/auth/SecurityConfig.java")
node("securitycontrol.rate-limiting", "Rate limiting", "SecurityControl",
     "REQ-RATE-001 (login) and REQ-RATE-002 (general) rate limiting.",
     confidence="medium",
     evidence="src/backend/src/main/java/com/supplychain/backend/auth/SecurityConfig.java")
node("securitycontrol.audit-logging", "Risk-assessment audit logging", "SecurityControl",
     "Every read of order listings/detail/risk-history is logged with user, params and endpoint "
     "(REQ-AUDIT-001/002/003) -- never a quasi-identifier value in the log line itself.",
     evidence="src/backend/src/main/java/com/supplychain/backend/orders/OrderController.java")
node("securitycontrol.bcrypt-password-encoding", "BCrypt password hashing", "SecurityControl",
     "AppUser.credential_reference stores a BCrypt hash via Spring Security's "
     "BCryptPasswordEncoder bean.",
     evidence="src/backend/src/main/java/com/supplychain/backend/auth/SecurityConfig.java")

node("tradeoff.csrf-disabled", "CSRF protection disabled", "TradeOff",
     "SecurityConfig disables CSRF protection. Documented in the class's own Javadoc as 'a known "
     "simplification, not a SEC-THREATMODEL-001 decision' -- the minimal choice to make the JSON "
     "API usable from the Angular frontend without inventing an unrequested token scheme. "
     "Explicitly flagged as needing revisiting before any real deployment.",
     evidence="src/backend/src/main/java/com/supplychain/backend/auth/SecurityConfig.java")

node("technicaldebt.docker-compose-comment-stale", "Stale docker-compose.yml status comment",
     "TechnicalDebt",
     "The compose file's header comment says ml-service and frontend 'have no Dockerfile or "
     "application code yet' -- both now exist (src/ml-service/Dockerfile, "
     "src/frontend/Dockerfile) and the CI workflow builds images for all three services. The "
     "comment was not updated as the project progressed.",
     evidence="infra/docker/docker-compose.yml")

node("limitation.frontend-tests-not-run-in-ci", "Frontend unit tests not run in CI", "Limitation",
     "The frontend-build CI job runs `npm run build` only -- it never runs the Angular test "
     "runner, even though Karma/Jasmine spec files exist (risk-dashboard-page.component.spec.ts, "
     "risk-level-badge.component.spec.ts). Those specs are UNTESTED by CI, however correct they "
     "are locally.",
     evidence=".github/workflows/deploy.yml")

node("limitation.batch-cadence-not-finalized", "Batch-scoring cadence not finalized", "Limitation",
     "BATCH_SCORING_CADENCE_CRON is passed through docker-compose.yml but its value is explicitly "
     "marked TBD (ARCH-CONSISTENCY-001 CONS-005) -- there is no evidence in this repository of an "
     "actual scheduler triggering BatchScoringService.runBatch() on a cadence; it is only ever "
     "triggered on demand via BatchScoringController.",
     evidence="infra/docker/docker-compose.yml")

node("limitation.risk-band-thresholds-not-calibrated", "Risk-band thresholds not calibrated",
     "Limitation",
     "RiskBandThresholds' 0.70/0.40 cut points are round numbers chosen to match the Phase-3 stub "
     "data's visual band distribution, not derived from a cost-benefit analysis of false "
     "positives/negatives or calibrated against the trained model's real score distribution.",
     evidence="src/backend/src/main/java/com/supplychain/backend/scoring/RiskBandThresholds.java")

node("limitation.redis-not-introduced", "No cross-instance cache (Redis) introduced", "Limitation",
     "CacheConfig uses a single-instance ConcurrentMapCacheManager; Redis, named as the design's "
     "optional next layer, is deliberately not added because nothing in current traffic needs a "
     "cross-instance cache.",
     evidence="src/backend/src/main/java/com/supplychain/backend/scoring/CacheConfig.java")

node("failurescenario.ml-service-unreachable", "ML service unreachable during batch run",
     "FailureScenario",
     "Whole-batch failure: if the ML service is unreachable or returns a non-2xx for the whole "
     "call, the batch run aborts with no writes at all -- the previous cycle's scores remain the "
     "latest ones.",
     evidence="src/backend/src/main/java/com/supplychain/backend/scoring/BatchScoringService.java")

node("failurescenario.unseen-category-per-order", "Unseen categorical value for one order",
     "FailureScenario",
     "Per-order failure: an order whose categorical feature value was never seen during training "
     "raises KeyError in scoring.py; the ML service omits that order from /score's response "
     "(never a fabricated score), and the backend simply leaves it unscored that cycle.",
     evidence="src/ml-service/app/scoring.py")

node("failurescenario.model-not-loaded", "No model artifacts loaded at startup",
     "FailureScenario",
     "If model.joblib/encoders.json are missing at ML-service startup, /score and /model-info "
     "both return HTTP 503 model_unavailable -- an honest failure rather than a fabricated "
     "prediction.",
     evidence="src/ml-service/app/main.py")

for rid, label, desc in [
    ("requirement.fr-031-batch-scoring", "FR-031: Batch risk scoring",
     "Score all scorable orders against the ML service in a batch job, not a per-order "
     "synchronous API call."),
    ("requirement.fr-032-risk-queue", "FR-032: Risk queue", "List orders filterable by risk "
     "band and status."),
    ("requirement.fr-033-order-detail-history", "FR-033: Order detail + risk history",
     "Single-order detail view plus its full risk-assessment history."),
    ("requirement.fr-034-authentication", "FR-034: Authentication",
     "Any risk list, detail view or underlying order data requires an authenticated session."),
]:
    node(rid, label, "Requirement", desc, confidence="medium",
         evidence="docs/PRD.md")

# ---------------------------------------------------------------------------
# TESTS
# ---------------------------------------------------------------------------
_be_test_dir = "src/backend/src/test/java/com/supplychain/backend"
for tid, label, path in [
    ("test.backend-application-tests", "BackendApplicationTests",
     f"{_be_test_dir}/BackendApplicationTests.java"),
    ("test.security-requirements-integration-tests", "SecurityRequirementsIntegrationTests",
     f"{_be_test_dir}/SecurityRequirementsIntegrationTests.java"),
    ("test.mlcheck-controller-tests", "MlCheckControllerTests",
     f"{_be_test_dir}/mlcheck/MlCheckControllerTests.java"),
    ("test.order-api-integration-tests", "OrderApiIntegrationTests",
     f"{_be_test_dir}/orders/OrderApiIntegrationTests.java"),
    ("test.batch-scoring-service-integration-tests", "BatchScoringServiceIntegrationTests",
     f"{_be_test_dir}/scoring/BatchScoringServiceIntegrationTests.java"),
    ("test.batch-scoring-unreachable-tests", "BatchScoringUnreachableMlServiceTests",
     f"{_be_test_dir}/scoring/BatchScoringUnreachableMlServiceTests.java"),
    ("test.risk-band-thresholds-test", "RiskBandThresholdsTest",
     f"{_be_test_dir}/scoring/RiskBandThresholdsTest.java"),
]:
    node(tid, label, "Test", f"JUnit test: {label}.", source_files=[path], evidence=path)

for tid, label, path in [
    ("test.ml-service-feature-contract-test", "test_feature_contract.py",
     "src/ml-service/tests/test_feature_contract.py"),
    ("test.ml-service-service-test", "test_service.py", "src/ml-service/tests/test_service.py"),
]:
    node(tid, label, "Test", f"pytest test: {label}.", source_files=[path], evidence=path)

for tid, label, path in [
    ("test.frontend-risk-dashboard-spec", "risk-dashboard-page.component.spec.ts",
     "src/frontend/src/app/risk-dashboard/risk-dashboard-page.component.spec.ts"),
    ("test.frontend-risk-level-badge-spec", "risk-level-badge.component.spec.ts",
     "src/frontend/src/app/shared/risk-level-badge.component.spec.ts"),
]:
    node(tid, label, "Test", f"Karma/Jasmine spec: {label}. Not executed by CI -- see "
         "limitation.frontend-tests-not-run-in-ci.", source_files=[path], evidence=path,
         status="UNTESTED")

# ---------------------------------------------------------------------------
# INTERVIEW TOPICS
# ---------------------------------------------------------------------------
for iid, label, desc in [
    ("interview.architecture-overview", "System architecture overview",
     "Four-service architecture, request flow from browser to database, and why each boundary "
     "(frontend/backend/ML service) is a separate process."),
    ("interview.ml-inference-design", "ML inference service design",
     "Why inference is a separate Python service (ADR-0004), the strict 9-feature contract, "
     "leakage-free encoder fitting, and honest-failure behavior for unseen categories/missing "
     "model."),
    ("interview.security-model", "Security model",
     "Session auth, CORS, rate limiting, audit logging, and the deliberate CSRF trade-off."),
    ("interview.data-model", "Data model",
     "Normalized schema, the JSONB feature-snapshot column, and why it exists."),
    ("interview.deployment-cicd", "Deployment and CI/CD",
     "GitHub Actions test/build/push/deploy pipeline, GHCR image tagging, and the VPS's "
     "pull-only deploy model."),
    ("interview.frontend-architecture", "Frontend architecture",
     "Angular standalone components, signal-based state, route guards, and the app's own "
     "client-side caching."),
    ("interview.reliability-failure-handling", "Reliability and failure handling",
     "Whole-batch vs per-order failure semantics in batch scoring, and the 503 model_unavailable "
     "contract."),
    ("interview.performance-caching", "Performance and caching",
     "Two cooperating caches (backend Spring cache, frontend 10s cache), their one invalidation "
     "rule, and why Redis was deliberately not introduced."),
]:
    node(iid, label, "InterviewTopic", desc, confidence="medium", evidence="INFERRED_RATIONALE",
         notes="Synthesized from the graph's own evidence to organize interview preparation; not "
               "itself a document in the repository.")

# ===========================================================================
# EDGES
# ===========================================================================

# --- Project containment -----------------------------------------------------
for child in ["module.frontend", "module.backend", "module.ml-service", "module.database",
              "module.infra", "subsystem.training-pipeline"]:
    edge("project.supply-chain-optimization", child, "CONTAINS",
         f"{child} is a top-level part of the project.", "README.md")

# --- Backend module containment ----------------------------------------------
for c in ["controller.auth-controller", "controller.order-controller", "controller.system-controller",
          "controller.mlcheck-controller", "controller.batch-scoring-controller",
          "controller.ping-controller", "service.order-service", "service.batch-scoring-service",
          "middleware.security-config", "middleware.rate-limit-filter", "class.login-rate-limiter",
          "class.ml-service-client", "class.risk-band-thresholds", "class.cache-config",
          "class.app-user-details-service", "repository.order-repository",
          "repository.customer-repository", "repository.customer-location-repository",
          "repository.shipment-repository", "repository.risk-assessment-repository",
          "repository.app-user-repository", "repository.ping-repository",
          "entity.order", "entity.customer", "entity.customer-location", "entity.shipment",
          "entity.risk-assessment", "entity.app-user", "entity.ping-record",
          "cache.orders-listing-cache"]:
    edge("module.backend", c, "CONTAINS", f"{c} is implemented inside src/backend.",
         "src/backend/src/main/java/com/supplychain/backend")

for c in ["service.ml-inference-api", "class.model-loader", "class.scoring-engine"]:
    edge("module.ml-service", c, "CONTAINS", f"{c} is implemented inside src/ml-service.",
         "src/ml-service/app")

for c in ["backgroundjob.train-model-script", "evaluator.data-drift-check-script",
          "model.adaboost-late-delivery-risk", "algorithm.adaboost", "file.model-joblib",
          "file.encoders-json", "dataset.final-sample-csv"]:
    edge("subsystem.training-pipeline", c, "CONTAINS", f"{c} belongs to the offline training "
         "pipeline.", "scripts/ml")

for c in ["table.order", "table.customer", "table.customer-location", "table.shipment",
          "table.risk-assessment", "table.app-user", "table.ping"]:
    edge("module.database", c, "CONTAINS", f"{c} is a table in the schema.",
         "scripts/db/001_init_schema.sql")
edge("module.database", "database.postgresql", "IMPLEMENTED_IN", "The schema is hosted on this "
     "PostgreSQL 16 instance.", "scripts/db/001_init_schema.sql")

for c in ["component.app-shell", "component.sidebar-navigation", "component.top-navigation",
          "component.login", "component.risk-dashboard-page", "component.order-risk-table",
          "component.risk-kpi-card", "component.risk-distribution-chart", "component.orders-page",
          "component.orders-table", "component.risk-detail", "component.batch-scoring-page",
          "component.ml-monitoring-page", "component.reports-page",
          "component.category-risk-breakdown", "component.settings-page",
          "component.patch-notes-page", "component.understand-repository-page",
          "component.repository-explorer", "component.architecture-graph",
          "component.risk-level-badge", "component.shared-state-ui",
          "service.frontend-auth-service", "service.frontend-order-service",
          "service.frontend-ml-monitoring-service", "guard.auth-guard",
          "function.data-drift-util"]:
    edge("module.frontend", c, "CONTAINS", f"{c} is implemented inside src/frontend.",
         "src/frontend/src/app")

for c in ["ciworkflow.github-actions-deploy", "deployment.docker-compose-dev",
          "deployment.docker-compose-prod", "deployment.vps-hostinger",
          "container.frontend-image", "container.backend-image", "container.ml-service-image"]:
    edge("module.infra", c, "CONTAINS", f"{c} is part of infra/CI tooling.",
         "infra/docker; .github/workflows")

# --- Backend internal wiring -------------------------------------------------
edge("controller.order-controller", "service.order-service", "DEPENDS_ON",
     "OrderController delegates listOrders/getOrderDetail/getRiskHistory to OrderService.",
     "src/backend/src/main/java/com/supplychain/backend/orders/OrderController.java")
edge("controller.auth-controller", "class.login-rate-limiter", "DEPENDS_ON",
     "Login attempts are checked against LoginRateLimiter before authenticating.",
     "src/backend/src/main/java/com/supplychain/backend/auth/AuthController.java")
edge("controller.auth-controller", "repository.app-user-repository", "DEPENDS_ON",
     "Authentication ultimately reads AppUser rows via Spring Security's AuthenticationManager.",
     "src/backend/src/main/java/com/supplychain/backend/auth/AuthController.java", confidence="medium")
edge("controller.batch-scoring-controller", "service.batch-scoring-service", "DEPENDS_ON",
     "BatchScoringController calls BatchScoringService.runBatch().",
     "src/backend/src/main/java/com/supplychain/backend/scoring/BatchScoringController.java")
edge("controller.mlcheck-controller", "class.ml-service-client", "DEPENDS_ON",
     "MlCheckController's /api/ml-check uses MlServiceClient to reach the ML service.",
     "src/backend/src/main/java/com/supplychain/backend/mlcheck/MlCheckController.java")
edge("controller.system-controller", "class.ml-service-client", "DEPENDS_ON",
     "System/model-info relay endpoints read model metadata via MlServiceClient.",
     "src/backend/src/main/java/com/supplychain/backend/orders/SystemController.java",
     confidence="medium")
edge("controller.ping-controller", "repository.ping-repository", "DEPENDS_ON",
     "PingController writes/reads a ping row via PingRepository.",
     "src/backend/src/main/java/com/supplychain/backend/ping/PingController.java")

for c in ["controller.auth-controller", "controller.order-controller", "controller.system-controller",
          "controller.batch-scoring-controller"]:
    edge(c, "middleware.security-config", "PROTECTED_BY",
         "Every endpoint except /actuator/health, /api/ping and /api/ml-check requires an "
         "authenticated session, enforced by SecurityConfig's filter chain.",
         "src/backend/src/main/java/com/supplychain/backend/auth/SecurityConfig.java")
edge("middleware.security-config", "middleware.rate-limit-filter", "DEPENDS_ON",
     "GeneralRateLimitFilter is wired in ahead of UsernamePasswordAuthenticationFilter.",
     "src/backend/src/main/java/com/supplychain/backend/auth/SecurityConfig.java")
edge("middleware.security-config", "class.app-user-details-service", "DEPENDS_ON",
     "The AuthenticationManager bean resolves user details through AppUserDetailsService.",
     "src/backend/src/main/java/com/supplychain/backend/auth/SecurityConfig.java", confidence="medium")
edge("class.app-user-details-service", "repository.app-user-repository", "DEPENDS_ON",
     "AppUserDetailsService loads AppUser rows by username.",
     "src/backend/src/main/java/com/supplychain/backend/auth/AppUserDetailsService.java",
     confidence="medium")

edge("service.order-service", "repository.order-repository", "DEPENDS_ON",
     "OrderService reads/writes orders via OrderRepository.",
     "src/backend/src/main/java/com/supplychain/backend/scoring/BatchScoringService.java")
edge("service.order-service", "repository.risk-assessment-repository", "DEPENDS_ON",
     "OrderService reads risk-assessment rows for detail/history views.",
     "src/backend/src/main/java/com/supplychain/backend/orders/OrderController.java",
     confidence="medium")
edge("service.order-service", "cache.orders-listing-cache", "USES",
     "listOrders() is fronted by the ordersListing Spring cache; evictOrdersListingCache() clears "
     "it after a batch-scoring run.",
     "src/backend/src/main/java/com/supplychain/backend/scoring/CacheConfig.java")
edge("service.order-service", "limitation.redis-not-introduced", "HAS_LIMITATION",
     "The cache is single-instance (ConcurrentMapCacheManager); Redis was deliberately not added.",
     "src/backend/src/main/java/com/supplychain/backend/scoring/CacheConfig.java")

edge("service.batch-scoring-service", "repository.order-repository", "DEPENDS_ON",
     "Loads all orders to find which are scorable.",
     "src/backend/src/main/java/com/supplychain/backend/scoring/BatchScoringService.java")
edge("service.batch-scoring-service", "repository.shipment-repository", "DEPENDS_ON",
     "Looks up each order's shipment to build its feature vector (shippingMode).",
     "src/backend/src/main/java/com/supplychain/backend/scoring/BatchScoringService.java")
edge("service.batch-scoring-service", "repository.customer-location-repository", "DEPENDS_ON",
     "Looks up each order's customer location to build its feature vector (city/zipcode).",
     "src/backend/src/main/java/com/supplychain/backend/scoring/BatchScoringService.java")
edge("service.batch-scoring-service", "repository.risk-assessment-repository", "WRITES_TO",
     "Persists one new RiskAssessment row per successfully scored order.",
     "src/backend/src/main/java/com/supplychain/backend/scoring/BatchScoringService.java")
edge("service.batch-scoring-service", "class.ml-service-client", "CALLS",
     "Calls MlServiceClient.score() once for the whole batch of scorable orders.",
     "src/backend/src/main/java/com/supplychain/backend/scoring/BatchScoringService.java")
edge("service.batch-scoring-service", "class.risk-band-thresholds", "USES",
     "Converts each returned riskScore into a riskBand via RiskBandThresholds.bandFor().",
     "src/backend/src/main/java/com/supplychain/backend/scoring/BatchScoringService.java")
edge("service.batch-scoring-service", "service.order-service", "TRIGGERS",
     "On a successful run with at least one scored order, calls "
     "orderService.evictOrdersListingCache().",
     "src/backend/src/main/java/com/supplychain/backend/scoring/BatchScoringService.java")
edge("service.batch-scoring-service", "requirement.fr-031-batch-scoring", "IMPLEMENTS",
     "BatchScoringService is FR-031's real (non-stub) implementation.",
     "src/backend/src/main/java/com/supplychain/backend/scoring/BatchScoringService.java")
edge("service.batch-scoring-service", "failurescenario.ml-service-unreachable", "HANDLES_FAILURE",
     "Aborts the whole run with no writes if the ML service is unreachable or returns non-2xx.",
     "src/backend/src/main/java/com/supplychain/backend/scoring/BatchScoringService.java")
edge("class.risk-band-thresholds", "limitation.risk-band-thresholds-not-calibrated",
     "HAS_LIMITATION", "bandFor()'s thresholds are a documented first cut, not a calibrated "
     "business decision.",
     "src/backend/src/main/java/com/supplychain/backend/scoring/RiskBandThresholds.java")
edge("service.batch-scoring-service", "limitation.batch-cadence-not-finalized", "HAS_LIMITATION",
     "No scheduler triggers runBatch() automatically; BATCH_SCORING_CADENCE_CRON is TBD.",
     "infra/docker/docker-compose.yml")

edge("class.ml-service-client", "service.ml-inference-api", "COMMUNICATES_WITH",
     "HTTP POST to the ML service's /score (and /model-info, /health) over the internal Docker "
     "network, using ml-service.base-url.",
     "src/backend/src/main/java/com/supplychain/backend/mlcheck/MlServiceClient.java")

for r, t in [
    ("entity.order", "table.order"), ("entity.customer", "table.customer"),
    ("entity.customer-location", "table.customer-location"),
    ("entity.shipment", "table.shipment"), ("entity.risk-assessment", "table.risk-assessment"),
    ("entity.app-user", "table.app-user"), ("entity.ping-record", "table.ping"),
]:
    edge(r, t, "STORES_IN", f"{r} is the JPA mapping for the {t} table.",
         "scripts/db/001_init_schema.sql")

for repo, ent in [
    ("repository.order-repository", "entity.order"),
    ("repository.customer-repository", "entity.customer"),
    ("repository.customer-location-repository", "entity.customer-location"),
    ("repository.shipment-repository", "entity.shipment"),
    ("repository.risk-assessment-repository", "entity.risk-assessment"),
    ("repository.app-user-repository", "entity.app-user"),
    ("repository.ping-repository", "entity.ping-record"),
]:
    edge(repo, ent, "READS_FROM", f"{repo} is the Spring Data JPA repository for {ent}.",
         f"src/backend/src/main/java/com/supplychain/backend")

edge("entity.order", "entity.customer", "DEPENDS_ON", "Order has a ManyToOne to Customer.",
     "src/backend/src/main/java/com/supplychain/backend/domain/Order.java")
edge("entity.risk-assessment", "entity.order", "DEPENDS_ON",
     "RiskAssessment has a ManyToOne to Order.",
     "src/backend/src/main/java/com/supplychain/backend/domain/RiskAssessment.java")

# --- ML service internal wiring ---------------------------------------------
edge("service.ml-inference-api", "class.model-loader", "DEPENDS_ON",
     "main.py's lifespan calls load_artifacts() once at startup.", "src/ml-service/app/main.py")
edge("service.ml-inference-api", "class.scoring-engine", "DEPENDS_ON",
     "POST /score calls score_order() for each order in the request.",
     "src/ml-service/app/main.py")
edge("class.model-loader", "file.model-joblib", "READS_FROM",
     "Loads the serialized AdaBoostClassifier.", "src/ml-service/app/model_loader.py")
edge("class.model-loader", "file.encoders-json", "READS_FROM",
     "Loads target/dummy encoding maps, metrics, category frequencies and library versions.",
     "src/ml-service/app/model_loader.py")
edge("class.scoring-engine", "model.adaboost-late-delivery-risk", "USES",
     "score_order() calls the loaded model's predict_proba (falling back to predict).",
     "src/ml-service/app/scoring.py")
edge("class.scoring-engine", "failurescenario.unseen-category-per-order", "HANDLES_FAILURE",
     "Raises KeyError for an unseen non-customerId categorical value; main.py omits that order "
     "from the response rather than faking a score.",
     "src/ml-service/app/scoring.py")
edge("service.ml-inference-api", "failurescenario.model-not-loaded", "HANDLES_FAILURE",
     "/score and /model-info both return 503 model_unavailable when no artifacts are loaded.",
     "src/ml-service/app/main.py")
edge("model.adaboost-late-delivery-risk", "algorithm.adaboost", "IMPLEMENTS",
     "The trained model is an instance of scikit-learn's AdaBoostClassifier.",
     "scripts/ml/train_model.py")

edge("backgroundjob.train-model-script", "dataset.final-sample-csv", "CONSUMES",
     "train_model.py's SOURCE_CSV points at final_sample.csv.", "scripts/ml/train_model.py")
edge("backgroundjob.train-model-script", "model.adaboost-late-delivery-risk", "PRODUCES",
     "Fits and serializes the AdaBoostClassifier.", "scripts/ml/train_model.py")
edge("backgroundjob.train-model-script", "file.model-joblib", "PRODUCES",
     "Writes artifacts/model.joblib.", "scripts/ml/train_model.py")
edge("backgroundjob.train-model-script", "file.encoders-json", "PRODUCES",
     "Writes artifacts/encoders.json (encoders, metrics, category frequencies, library versions).",
     "scripts/ml/train_model.py")
edge("backgroundjob.train-model-script", "decision.adr-0007-model-storage-versioning",
     "JUSTIFIED_BY", "File-based artifact storage, not a model registry, per ADR-0007.",
     "docs/decisions/ADR-0007-model-storage-and-versioning.md")

edge("evaluator.data-drift-check-script", "file.encoders-json", "READS_FROM",
     "Reads encoders.json's categoryFrequencies as the training-distribution baseline.",
     "scripts/ml/data_drift_check.py")
edge("evaluator.data-drift-check-script", "database.postgresql", "READS_FROM",
     "Queries the same order+shipment+customer_location join BatchScoringService uses, directly "
     "against Postgres, to compute live category frequencies.",
     "scripts/ml/data_drift_check.py")
edge("evaluator.data-drift-check-script", "service.batch-scoring-service", "RELATED_TO",
     "Reimplements BatchScoringService's scorable-order join independently in Python for "
     "comparison purposes -- the two are not code-shared, so a change to one's join logic could "
     "silently diverge from the other's.",
     "scripts/ml/data_drift_check.py")

# --- Frontend internal wiring ------------------------------------------------
edge("component.app-shell", "component.sidebar-navigation", "CONTAINS", "Shell renders the "
     "sidebar.", "src/frontend/src/app/shell/app-shell.component.ts")
edge("component.app-shell", "component.top-navigation", "CONTAINS", "Shell renders the top bar.",
     "src/frontend/src/app/shell/app-shell.component.ts")
edge("component.risk-dashboard-page", "component.order-risk-table", "CONTAINS",
     "Dashboard renders the order risk table.",
     "src/frontend/src/app/risk-dashboard/risk-dashboard-page.component.ts")
edge("component.risk-dashboard-page", "component.risk-kpi-card", "CONTAINS",
     "Dashboard renders KPI cards.",
     "src/frontend/src/app/risk-dashboard/risk-dashboard-page.component.ts")
edge("component.risk-dashboard-page", "component.risk-distribution-chart", "CONTAINS",
     "Dashboard renders the risk distribution chart.",
     "src/frontend/src/app/risk-dashboard/risk-dashboard-page.component.ts")
edge("component.risk-dashboard-page", "component.shared-state-ui", "USES",
     "Uses the shared unavailable/empty-state components when trend data can't be shown.",
     "src/frontend/src/app/risk-dashboard/risk-trend-unavailable.component.ts")
edge("component.orders-page", "component.orders-table", "CONTAINS",
     "Orders page renders the orders table.", "src/frontend/src/app/orders/orders-page.component.ts")
edge("component.batch-scoring-page", "component.shared-state-ui", "USES",
     "Uses the shared unavailable-state component for run history.",
     "src/frontend/src/app/batch-scoring/batch-run-history-unavailable.component.ts")
edge("component.reports-page", "component.category-risk-breakdown", "CONTAINS",
     "Reports page renders the category risk breakdown widget.",
     "src/frontend/src/app/reports/reports-page.component.ts")
edge("component.understand-repository-page", "component.repository-explorer", "CONTAINS",
     "Renders the curated tech-stack/directory tables.",
     "src/frontend/src/app/understand-repository/understand-repository-page.component.ts")
edge("component.understand-repository-page", "component.architecture-graph", "CONTAINS",
     "Renders the existing, smaller Cytoscape architecture graph.",
     "src/frontend/src/app/understand-repository/understand-repository-page.component.ts")
edge("component.ml-monitoring-page", "function.data-drift-util", "USES",
     "Formats/derives drift display values.",
     "src/frontend/src/app/ml-monitoring/ml-monitoring-page.component.ts", confidence="medium")

for c in ["component.risk-dashboard-page", "component.orders-page", "component.risk-detail",
          "component.reports-page"]:
    edge(c, "service.frontend-order-service", "USES", f"{c} fetches order/risk data through "
         "OrderService.", "src/frontend/src/app/services/order.service.ts")
edge("component.batch-scoring-page", "service.frontend-order-service", "USES",
     "Calls triggerBatchScoring().", "src/frontend/src/app/services/order.service.ts")
edge("component.ml-monitoring-page", "service.frontend-ml-monitoring-service", "USES",
     "Fetches model-info/drift data.",
     "src/frontend/src/app/services/ml-monitoring.service.ts", confidence="medium")
edge("component.login", "service.frontend-auth-service", "USES",
     "Submits credentials via AuthService.", "src/frontend/src/app/services/auth.service.ts")
edge("guard.auth-guard", "service.frontend-auth-service", "DEPENDS_ON",
     "Checks AuthService's session state before allowing route activation.",
     "src/frontend/src/app/auth.guard.ts")

edge("service.frontend-auth-service", "controller.auth-controller", "COMMUNICATES_WITH",
     "POST/DELETE /auth/sessions over HTTPS with a session cookie.",
     "src/frontend/src/app/services/auth.service.ts")
edge("service.frontend-order-service", "controller.order-controller", "COMMUNICATES_WITH",
     "GET /orders, /orders/{id}, /orders/{id}/risk-assessments.",
     "src/frontend/src/app/services/order.service.ts")
edge("service.frontend-order-service", "controller.batch-scoring-controller", "COMMUNICATES_WITH",
     "POST /system/batch-scoring.", "src/frontend/src/app/services/order.service.ts")
edge("service.frontend-ml-monitoring-service", "controller.system-controller", "COMMUNICATES_WITH",
     "Reads model-info/system relay endpoints.",
     "src/frontend/src/app/services/ml-monitoring.service.ts", confidence="medium")
edge("module.frontend", "module.backend", "COMMUNICATES_WITH",
     "The Angular app calls the Spring Boot API with a session cookie for authenticated requests.",
     "src/frontend/src/app/shared/repository-metadata.data.ts")
edge("module.backend", "module.ml-service", "COMMUNICATES_WITH",
     "The backend forwards scoring requests to the FastAPI ML service and relays its responses.",
     "src/frontend/src/app/shared/repository-metadata.data.ts")
edge("module.backend", "database.postgresql", "DEPENDS_ON",
     "The backend reads/writes orders, customers and risk-assessment rows through Spring Data JPA.",
     "src/frontend/src/app/shared/repository-metadata.data.ts")

# --- Infra wiring ------------------------------------------------------------
for img, ctx_module in [("container.frontend-image", "module.frontend"),
                         ("container.backend-image", "module.backend"),
                         ("container.ml-service-image", "module.ml-service")]:
    edge("ciworkflow.github-actions-deploy", img, "PRODUCES",
         "build-and-push builds and pushes this image to GHCR, tagged :latest and :<sha>.",
         ".github/workflows/deploy.yml")
    edge(img, ctx_module, "IMPLEMENTED_IN",
         "The image is built from this module's own Dockerfile.", ".github/workflows/deploy.yml")
    edge(ctx_module, "ciworkflow.github-actions-deploy", "CONFIGURED_BY",
         "This module's tests/build are run as a CI job before any image is built.",
         ".github/workflows/deploy.yml")

edge("ciworkflow.github-actions-deploy", "deployment.docker-compose-prod", "TRIGGERS",
     "The deploy job SSHes into the VPS and runs `docker compose -f docker-compose.prod.yml ... "
     "up -d` with the freshly pushed images.", ".github/workflows/deploy.yml")
edge("deployment.docker-compose-prod", "deployment.vps-hostinger", "IMPLEMENTED_IN",
     "Brought up on the Hostinger VPS, which only ever pulls pre-built images.",
     ".github/workflows/deploy.yml")
edge("ciworkflow.github-actions-deploy", "limitation.frontend-tests-not-run-in-ci",
     "HAS_LIMITATION",
     "The frontend-build job runs only `npm run build`, never the Angular test runner.",
     ".github/workflows/deploy.yml")
edge("deployment.docker-compose-dev", "technicaldebt.docker-compose-comment-stale",
     "HAS_LIMITATION",
     "The file's own header comment about missing Dockerfiles is out of date.",
     "infra/docker/docker-compose.yml")

for c in ["module.frontend", "module.backend", "module.ml-service"]:
    edge("deployment.docker-compose-dev", c, "CONFIGURED_BY",
         "Builds and runs this module as a container in local development.",
         "infra/docker/docker-compose.yml")
edge("deployment.docker-compose-dev", "database.postgresql", "CONFIGURED_BY",
     "Runs the official postgres:16 image as the database container.",
     "infra/docker/docker-compose.yml")

for c in ["test.backend-application-tests", "test.security-requirements-integration-tests",
          "test.mlcheck-controller-tests", "test.order-api-integration-tests",
          "test.batch-scoring-service-integration-tests", "test.batch-scoring-unreachable-tests",
          "test.risk-band-thresholds-test"]:
    edge("ciworkflow.github-actions-deploy", c, "TRIGGERS",
         "Run by the backend-tests job (`mvn -B test`).", ".github/workflows/deploy.yml")
for c in ["test.ml-service-feature-contract-test", "test.ml-service-service-test"]:
    edge("ciworkflow.github-actions-deploy", c, "TRIGGERS",
         "Run by the ml-service-tests job (`pytest`).", ".github/workflows/deploy.yml")

# --- Test coverage -----------------------------------------------------------
edge("module.backend", "test.backend-application-tests", "TESTED_BY",
     "Spring context load / smoke test.", "src/backend/src/test/java/com/supplychain/backend/BackendApplicationTests.java")
edge("middleware.security-config", "test.security-requirements-integration-tests", "TESTED_BY",
     "Integration tests asserting the required endpoints are protected/open as specified.",
     "src/backend/src/test/java/com/supplychain/backend/SecurityRequirementsIntegrationTests.java")
edge("controller.mlcheck-controller", "test.mlcheck-controller-tests", "TESTED_BY",
     "Controller test for /api/ml-check.",
     "src/backend/src/test/java/com/supplychain/backend/mlcheck/MlCheckControllerTests.java")
edge("controller.order-controller", "test.order-api-integration-tests", "TESTED_BY",
     "Integration tests for /orders endpoints.",
     "src/backend/src/test/java/com/supplychain/backend/orders/OrderApiIntegrationTests.java")
edge("service.batch-scoring-service", "test.batch-scoring-service-integration-tests", "TESTED_BY",
     "Integration tests for the real batch-scoring flow.",
     "src/backend/src/test/java/com/supplychain/backend/scoring/BatchScoringServiceIntegrationTests.java")
edge("service.batch-scoring-service", "test.batch-scoring-unreachable-tests", "TESTED_BY",
     "Tests the whole-batch-abort path when the ML service is unreachable.",
     "src/backend/src/test/java/com/supplychain/backend/scoring/BatchScoringUnreachableMlServiceTests.java")
edge("class.risk-band-thresholds", "test.risk-band-thresholds-test", "TESTED_BY",
     "Unit tests for bandFor() threshold boundaries.",
     "src/backend/src/test/java/com/supplychain/backend/scoring/RiskBandThresholdsTest.java")
edge("class.scoring-engine", "test.ml-service-feature-contract-test", "TESTED_BY",
     "Tests the 9-feature contract and vector assembly.",
     "src/ml-service/tests/test_feature_contract.py")
edge("service.ml-inference-api", "test.ml-service-service-test", "TESTED_BY",
     "Tests /health, /model-info, /score behavior.", "src/ml-service/tests/test_service.py")
edge("component.risk-dashboard-page", "test.frontend-risk-dashboard-spec", "TESTED_BY",
     "Karma/Jasmine spec (not run in CI).",
     "src/frontend/src/app/risk-dashboard/risk-dashboard-page.component.spec.ts")
edge("component.risk-level-badge", "test.frontend-risk-level-badge-spec", "TESTED_BY",
     "Karma/Jasmine spec (not run in CI).",
     "src/frontend/src/app/shared/risk-level-badge.component.spec.ts")

# --- Design decisions, technology, requirements, security ------------------
for mod, dec, tech in [
    ("module.frontend", "decision.adr-0001-frontend-framework", "technology.angular-18"),
    ("module.backend", "decision.adr-0002-backend-framework", "technology.spring-boot-3"),
    ("module.database", "decision.adr-0003-database-selection", "technology.postgresql-16"),
    ("module.ml-service", "decision.adr-0004-ml-inference-architecture", "technology.fastapi"),
    ("module.infra", "decision.adr-0006-deployment-architecture", "technology.docker-compose"),
]:
    edge(mod, dec, "JUSTIFIED_BY", f"{mod} follows {dec}.", dec.replace("decision.", "docs/decisions/") + ".md" if False else "docs/decisions/")
    edge(mod, tech, "USES", f"{mod} is built on {tech}.", "docs/decisions/")

edge("middleware.security-config", "decision.adr-0005-authentication-strategy", "JUSTIFIED_BY",
     "SecurityConfig's own Javadoc cites ADR-0005 directly.",
     "docs/decisions/ADR-0005-authentication-strategy.md")
edge("class.ml-service-client", "decision.adr-0004-ml-inference-architecture", "JUSTIFIED_BY",
     "MlServiceClient's Javadoc cites ADR-0004 ('a separate Python service, never in-process').",
     "src/backend/src/main/java/com/supplychain/backend/mlcheck/MlServiceClient.java")
edge("file.model-joblib", "decision.adr-0007-model-storage-versioning", "JUSTIFIED_BY",
     "File-based model storage is ADR-0007's decision.",
     "docs/decisions/ADR-0007-model-storage-and-versioning.md")
edge("model.adaboost-late-delivery-risk", "technology.scikit-learn-adaboost", "USES",
     "Trained and served with scikit-learn's AdaBoostClassifier.", "scripts/ml/train_model.py")

edge("middleware.security-config", "securitycontrol.session-based-auth", "IMPLEMENTS",
     "Implements session-based auth end to end.",
     "src/backend/src/main/java/com/supplychain/backend/auth/SecurityConfig.java")
edge("middleware.security-config", "securitycontrol.cors-policy", "IMPLEMENTS",
     "Implements the CORS allow-list.",
     "src/backend/src/main/java/com/supplychain/backend/auth/SecurityConfig.java")
edge("middleware.security-config", "tradeoff.csrf-disabled", "HAS_TRADEOFF",
     "CSRF protection is explicitly disabled in this filter chain.",
     "src/backend/src/main/java/com/supplychain/backend/auth/SecurityConfig.java")
edge("middleware.rate-limit-filter", "securitycontrol.rate-limiting", "IMPLEMENTS",
     "General rate limiting (REQ-RATE-002).",
     "src/backend/src/main/java/com/supplychain/backend/auth/SecurityConfig.java")
edge("class.login-rate-limiter", "securitycontrol.rate-limiting", "IMPLEMENTS",
     "Login-specific rate limiting (REQ-RATE-001).",
     "src/backend/src/main/java/com/supplychain/backend/auth/AuthController.java")
edge("controller.order-controller", "securitycontrol.audit-logging", "IMPLEMENTS",
     "Logs every listOrders/getOrderDetail/getRiskHistory call with user and params.",
     "src/backend/src/main/java/com/supplychain/backend/orders/OrderController.java")
edge("authenticationprovider.spring-security-session", "securitycontrol.bcrypt-password-encoding",
     "USES", "Passwords are hashed with BCryptPasswordEncoder.",
     "src/backend/src/main/java/com/supplychain/backend/auth/SecurityConfig.java")
edge("authenticationprovider.spring-security-session", "decision.adr-0005-authentication-strategy",
     "JUSTIFIED_BY", "Session-based auth was selected in ADR-0005.",
     "docs/decisions/ADR-0005-authentication-strategy.md")

edge("controller.order-controller", "requirement.fr-032-risk-queue", "IMPLEMENTS",
     "GET /orders with riskBand/status filters implements FR-032.",
     "src/backend/src/main/java/com/supplychain/backend/orders/OrderController.java")
edge("controller.order-controller", "requirement.fr-033-order-detail-history", "IMPLEMENTS",
     "GET /orders/{id} and /orders/{id}/risk-assessments implement FR-033.",
     "src/backend/src/main/java/com/supplychain/backend/orders/OrderController.java")
edge("controller.auth-controller", "requirement.fr-034-authentication", "IMPLEMENTS",
     "Session login/logout implements FR-034.",
     "src/backend/src/main/java/com/supplychain/backend/auth/AuthController.java")
edge("middleware.security-config", "requirement.fr-034-authentication", "IMPLEMENTS",
     "Enforces FR-034's 'any risk list, detail view, or underlying order data' requirement.",
     "src/backend/src/main/java/com/supplychain/backend/auth/SecurityConfig.java")

# --- Interview topics ---------------------------------------------------------
_interview_links = {
    "interview.architecture-overview": ["project.supply-chain-optimization", "module.frontend",
                                        "module.backend", "module.ml-service", "module.database"],
    "interview.ml-inference-design": ["service.ml-inference-api", "class.scoring-engine",
                                       "class.model-loader", "model.adaboost-late-delivery-risk",
                                       "decision.adr-0004-ml-inference-architecture",
                                       "backgroundjob.train-model-script"],
    "interview.security-model": ["middleware.security-config", "class.login-rate-limiter",
                                  "middleware.rate-limit-filter",
                                  "decision.adr-0005-authentication-strategy",
                                  "tradeoff.csrf-disabled"],
    "interview.data-model": ["database.postgresql", "table.order", "table.risk-assessment",
                              "decision.adr-0003-database-selection"],
    "interview.deployment-cicd": ["ciworkflow.github-actions-deploy",
                                   "deployment.docker-compose-prod", "deployment.vps-hostinger",
                                   "decision.adr-0006-deployment-architecture"],
    "interview.frontend-architecture": ["module.frontend", "component.app-shell",
                                         "service.frontend-order-service",
                                         "decision.adr-0001-frontend-framework"],
    "interview.reliability-failure-handling": ["failurescenario.ml-service-unreachable",
                                                "failurescenario.unseen-category-per-order",
                                                "failurescenario.model-not-loaded",
                                                "service.batch-scoring-service"],
    "interview.performance-caching": ["cache.orders-listing-cache", "class.cache-config",
                                       "service.order-service", "limitation.redis-not-introduced"],
}
for itopic, targets in _interview_links.items():
    for t in targets:
        edge(itopic, t, "RELATED_TO", "Key component for this interview topic.",
             "INFERRED_RATIONALE", confidence="medium")

# ===========================================================================
# VALIDATION + OUTPUT
# ===========================================================================

def validate() -> dict:
    node_ids = [n["id"] for n in nodes]
    edge_ids = [e["id"] for e in edges]
    node_id_set = set(node_ids)

    duplicate_node_ids = sorted({x for x in node_ids if node_ids.count(x) > 1})
    duplicate_edge_ids = sorted({x for x in edge_ids if edge_ids.count(x) > 1})
    broken_edges = [e["id"] for e in edges if e["source"] not in node_id_set or e["target"] not in node_id_set]
    bad_node_types = [n["id"] for n in nodes if n["type"] not in NODE_TYPES]
    bad_edge_rel = [e["id"] for e in edges if e["relationship"] not in RELATIONSHIP_TYPES]
    bad_statuses = [n["id"] for n in nodes if n["implementation_status"] not in STATUSES]
    no_evidence = [n["id"] for n in nodes if not n.get("evidence")]

    referenced = set()
    for e in edges:
        referenced.add(e["source"])
        referenced.add(e["target"])
    isolated_nodes = sorted(node_id_set - referenced)

    assert not duplicate_node_ids, f"duplicate node ids: {duplicate_node_ids}"
    assert not duplicate_edge_ids, f"duplicate edge ids: {duplicate_edge_ids}"
    assert not broken_edges, f"edges referencing missing nodes: {broken_edges}"
    assert not bad_node_types, f"invalid node types: {bad_node_types}"
    assert not bad_edge_rel, f"invalid relationships: {bad_edge_rel}"
    assert not bad_statuses, f"invalid statuses: {bad_statuses}"
    assert not no_evidence, f"nodes missing evidence: {no_evidence}"

    return {
        "duplicate_node_ids": duplicate_node_ids,
        "duplicate_edge_ids": duplicate_edge_ids,
        "broken_edges": broken_edges,
        "isolated_nodes": isolated_nodes,
        "total_nodes": len(nodes),
        "total_edges": len(edges),
    }


def statistics() -> dict:
    from collections import Counter
    node_types = Counter(n["type"] for n in nodes)
    rel_types = Counter(e["relationship"] for e in edges)
    status_counts = Counter(n["implementation_status"] for n in nodes)
    out_degree = Counter(e["source"] for e in edges)
    in_degree = Counter(e["target"] for e in edges)
    degree = Counter()
    for e in edges:
        degree[e["source"]] += 1
        degree[e["target"]] += 1

    node_id_set = {n["id"] for n in nodes}
    referenced = set()
    for e in edges:
        referenced.add(e["source"])
        referenced.add(e["target"])
    isolated = sorted(node_id_set - referenced)

    most_connected = sorted(degree.items(), key=lambda kv: -kv[1])[:15]

    # Detect simple 2/3-node cycles among DEPENDS_ON / CALLS / COMMUNICATES_WITH edges only
    dep_rels = {"DEPENDS_ON", "CALLS", "COMMUNICATES_WITH", "TRIGGERS"}
    adj: dict[str, set[str]] = {}
    for e in edges:
        if e["relationship"] in dep_rels:
            adj.setdefault(e["source"], set()).add(e["target"])
    cycles = []
    for a, outs in adj.items():
        for b in outs:
            if a in adj.get(b, set()):
                pair = tuple(sorted((a, b)))
                if pair not in cycles:
                    cycles.append(pair)

    return {
        "schema_version": SCHEMA_VERSION,
        "total_nodes": len(nodes),
        "total_edges": len(edges),
        "nodes_by_type": dict(sorted(node_types.items())),
        "nodes_by_category": dict(sorted(Counter(n["category"] for n in nodes).items())),
        "edges_by_relationship": dict(sorted(rel_types.items())),
        "nodes_by_implementation_status": dict(sorted(status_counts.items())),
        "implemented_vs_planned": {
            "implemented": status_counts.get("IMPLEMENTED", 0),
            "partially_implemented": status_counts.get("PARTIALLY_IMPLEMENTED", 0),
            "planned": status_counts.get("PLANNED", 0),
            "untested": status_counts.get("UNTESTED", 0),
            "legacy": status_counts.get("LEGACY", 0),
            "deprecated": status_counts.get("DEPRECATED", 0),
            "unverified": status_counts.get("UNVERIFIED", 0),
        },
        "unverified_nodes": sorted(n["id"] for n in nodes if n["implementation_status"] == "UNVERIFIED"),
        "disconnected_nodes": isolated,
        "most_connected_nodes": [{"id": k, "degree": v} for k, v in most_connected],
        "potential_two_node_cycles": [{"a": a, "b": b} for a, b in cycles],
        "average_node_confidence": None,
    }


def main() -> None:
    report = validate()
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    graph = {
        "schema_version": SCHEMA_VERSION,
        "generated_by": "project-knowledge-graph/scripts/generate_graph.py",
        "project": "Supply Chain Late-Delivery-Risk Prediction",
        "nodes": nodes,
        "edges": edges,
    }
    (DATA_DIR / "project_graph.json").write_text(json.dumps(graph, indent=2), encoding="utf-8")

    schema = {
        "schema_version": SCHEMA_VERSION,
        "node_types": sorted(NODE_TYPES),
        "relationship_types": sorted(RELATIONSHIP_TYPES),
        "implementation_statuses": sorted(STATUSES),
        "required_node_fields": ["id", "name", "type", "category", "description",
                                  "implementation_status", "source_files", "source_symbols",
                                  "technologies", "tags", "confidence", "evidence", "notes"],
        "required_edge_fields": ["id", "source", "target", "relationship", "description",
                                  "evidence", "confidence", "implementation_status"],
        "validation_constraints": [
            "Every edge's source and target must reference an existing node id.",
            "Node ids and edge ids must each be unique.",
            "node.type must be one of node_types; edge.relationship must be one of "
            "relationship_types; implementation_status must be one of implementation_statuses.",
            "Every node must carry a non-empty evidence field naming a real repository path "
            "(or 'INFERRED_RATIONALE' / 'UNVERIFIED' when no file evidence exists).",
        ],
    }
    (DATA_DIR / "graph_schema.json").write_text(json.dumps(schema, indent=2), encoding="utf-8")

    stats = statistics()
    (DATA_DIR / "graph_statistics.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")

    print(f"Wrote {report['total_nodes']} nodes, {report['total_edges']} edges to {DATA_DIR}")
    print(f"Disconnected nodes: {stats['disconnected_nodes']}")
    print(f"Potential 2-node cycles: {len(stats['potential_two_node_cycles'])}")


if __name__ == "__main__":
    main()
