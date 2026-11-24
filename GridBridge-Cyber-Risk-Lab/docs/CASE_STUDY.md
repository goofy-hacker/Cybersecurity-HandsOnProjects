# Case Study · Data Integrity vs Vendor Risk at GridBridge

## Decision question

With constrained engineering resources, should the company first invest in DER telemetry integrity controls, or expand vendor assurance monitoring?

## Initial risk analysis

The register suggests that **R-003 (DER telemetry manipulation)** has a greater modeled residual expected annual loss than **R-005 (vendor compromise)**. That is not a measured comparison. It follows from the modeled frequency, event severity, control efficacy and confidence assumptions. Their ranking could reverse after new evidence or input challenge.

The telemetry integrity scenario can affect data trust and product decision quality, while the vendor scenario combines a third-party attack surface, customer data access and uncertainty in the supplier control environment. Their drivers differ: authenticity/lineage for R-003; assurance, access boundaries and contractual response for R-005.

## Engineering hypotheses and evidence challenge

**R-003 hypotheses:** verify authenticity of source payloads, implement replay controls, assert data-quality invariants, and add anomaly triage. Evidence requests: signed-ingest design, test results for invalid data, alert-to-ticket linkage, rollback playbooks, data-owner signoff and a sample size justification.

**R-005 hypotheses:** introduce vendor criticality tiering, refresh assessment cadence, validate subprocessor inventory and breach notification, and reduce high-privilege vendor access. Evidence requests: current assurance documents, contract excerpts, data flow map, vendor compensating controls, accepted exceptions, dates and approvals.

## Management decision and staged treatment

A defensible approach is not to optimize only for the largest point estimate. Prioritize near-term technical containment of telemetry provenance gaps while launching a focused supplier evidence campaign. Make the final allocation conditional on sensitivity analysis and source evidence verification. If vendor compromise becomes a broader common-cause scenario, the vendor risk could dominate.

**Decision gates:** (1) risk-owner signoff on event definitions, (2) documented controls test plan, (3) treatment budget and due date, (4) residual risk reassessment with post-change evidence, (5) leadership approval when above appetite.

## Portfolio significance

The project demonstrates the *engineering* that can support GRC: numerical risk models, robust validation, traceable identifiers, control-assurance thinking, scenario sensitivity, Monte Carlo stress testing and reproducible decision reporting. It does not imply independently conducted audits of a real company.
