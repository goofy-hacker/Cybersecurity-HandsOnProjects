# Technology-First GRC Portfolio · Local Interactive Roadmap

All projects use **synthetic or published data**, have a **reproducible local runtime**, an **interactive analyst dashboard**, a **tested Python backend**, machine-readable exports, a short technical architecture note, test coverage, and traceable evidence limitations. Each will live in an independently publishable GitHub repository, linked from sayee.dev. Projects can exchange versioned risk, control, and evidence schemas while remaining runnable individually.

| # | Repository / working title | Technical core | Interactive investigation |
|---|---|---|---|
| 1 | `gridbridge-cyber-risk-lab` | Python Monte Carlo risk engine; NIST-informed scenarios; cross-referenced evidence; automated reporting | Risk registers, portfolio loss distributions, what-if controls and executive decisions **(initial build complete)** |
| 2 | `policy-as-code-compliance-studio` | Declarative YAML policies, JSON Schema validation, OPA/Rego evaluation, change-diff scanner, control coverage tests | Upload a simulated policy set, run compliance tests, compare policy versions, explain rule failures |
| 3 | `continuous-compliance-gap-engine` | Evidence schema, control requirement graph, evidence staleness scoring, framework crosswalk checks, dependency-aware remediation | Choose a CSF outcome, inspect evidence lineage, identify failed controls, reprioritize corrective actions |
| 4 | `vendor-risk-intelligence-lab` | Vendor questionnaire engine, data-flow graph, supplier concentration stress tests, cryptographic evidence manifest, contracting exception workflow | Vendor comparison, risk acceptance approvals, business dependencies and third-party breach what-if |
| 5 | `startup-security-governance-control-plane` | RBAC/approval workflow, append-only decision logs, versioned control ownership, risk acceptance timeouts | Switch stakeholder role, request exceptions, audit approvals and escalation pathways |
| 6 | `grc-observability-dashboard` | Event ingestion, analytics transformations, KPI lineage, anomaly detection, synthetic remediation queue | Drill into KRI/KPI trends, owner SLAs, risk appetite and assurance confidence |
| 7 | `audit-evidence-assurance-workbench` | Evidence request tickets, sample selection logic, deterministic test procedures, exception and CAPA state machine | Run a simulated audit, inspect traceable evidence, find exceptions, validate retest decisions |
| 8 | `privacy-impact-dataflow-mapper` | Data classification model, consent/retention rules, graph traversal, minimization and retention test harness | Explore data flows, simulate third-party transfers, generate a synthetic privacy assessment |
| 9 | `security-awareness-experiment-lab` | Simulated education experiment, question bank, measurement bias analysis, randomized cohort analysis | Evaluate safe, fictional awareness exercises and view uncertainty in improvement estimates |
| 10 | `resilience-tabletop-simulator` | Dependency graph, discrete-event service outage simulation, backup/restore test data, RTO/RPO calculations | Run ransomware/region-outage tabletop scenarios, see cascading impacts and generate after-action reports |

## Minimum standard for every repo

1. Fully offline/local run after dependency installation; no paid SaaS required.
2. Dashboard must let a reviewer change inputs and see documented downstream consequences.
3. Data validation plus at least core unit tests and CI.
4. Clear lineage: source data → transformation → result → evidence caveat → decision.
5. Artifact provenance and no misrepresentation of simulated work as real audits.
6. GitHub README, architecture, threat/risk rationale, demo instructions, screenshots captured from the running application, and portfolio summary.
7. Cross-project integration via explicitly versioned sample datasets, **not** a brittle hidden dependency on another repository.

## First-project exit gate

Before publishing: install Streamlit in a supported Python venv, smoke-test all six pages in an actual browser, confirm editing/import/export, run the full test suite, capture real screenshots from the running app, review CSF tags for formal mapping accuracy, and document the limitations. This initial distribution passed Python unit tests but Streamlit browser execution still requires a dependency-enabled environment.
