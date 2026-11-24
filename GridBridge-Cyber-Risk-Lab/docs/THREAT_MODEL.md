# Threat Model · Fictional Energy Analytics SaaS

## Business missions

Provide reliable DER telemetry ingestion, forecast analytics, and customer API access while protecting customer data, intellectual property, and service integrity.

## Assets and trust boundaries

| Asset / service | Trust boundary | Relevant failure modes |
|---|---|---|
| Customer identity and tenant permissions | Internet ↔ IAM ↔ SaaS tenant | Token theft, privilege abuse, excessive roles |
| DER telemetry ingest API | External supplier ↔ ingest gateway | Malformed, replayed or manipulated telemetry |
| Forecasting pipeline and AI training data | Data lake ↔ feature store ↔ ML service | Poisoned records, provenance breaks, undetected drift |
| CI/CD control plane | Developer endpoint ↔ pipeline ↔ production | Secrets exposure, privileged build identities |
| Azure storage | App service ↔ storage policy | Overbroad ACL, retention failures |
| Third-party SaaS vendors | Contractual and technical dependencies | Supplier compromise, SLA/incident notification failures |
| Customer API | Public gateway ↔ backend compute | DoS, rate limit failure, unauthorized changes |

## Priority paths and mitigations

**Scenario R-003 — DER forecast integrity:** An external supplier or integration attacker tampers with telemetry when an ingest path has weak integrity verification. Model consequence: polluted forecasts and costly operational response. Design hypotheses: schema validation, signed payloads, replay detection, anomaly review and integrity provenance. Owner: Data Engineering. Required evidence in a real program: ingest configuration, data lineage, validation coverage, negative test results, exception handling and incident tickets.

**Scenario R-005 — Third-party data exposure:** A vendor with data access is compromised and assurance documentation is stale. Model consequence: disclosure, breach response and customer impact. Design hypotheses: least-privilege contracts and integrations, current assurance reports, incident-notice SLAs and tested offboarding. Owner: Vendor Risk. Real evidence: contract, approved data inventory, latest report review, vendor response and exceptions.

**Scenario R-013 — AI training-data poisoning:** A contributor contaminates upstream training data without adequate provenance and drift gates. Model consequence: loss of model integrity and misleading analytics. Design hypotheses: signed training sets, lineage, holdout testing, anomaly thresholds, rollback approval. Owner: ML Engineering. Real evidence: dataset manifests, pipeline tests and sign-offs.

## Threat modeling method

Use scenario-driven decompositions: actor → access path → vulnerable boundary → loss event → business effect → defense claim → validation request. In a real environment, enrich with asset relationships and relevant threat intelligence; do not infer exploitability from risk score alone.
