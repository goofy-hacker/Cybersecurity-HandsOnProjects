# GridBridge 2.0 | Cyber Risk Intelligence Lab

![Domain](https://img.shields.io/badge/Domain-Cybersecurity%20GRC-087F79)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-red)
![Tests](https://img.shields.io/badge/Tests-82%20Passed-brightgreen)
![Data](https://img.shields.io/badge/Data-Synthetic-orange)

## Executive Overview

GridBridge is an enterprise cybersecurity governance,
risk management and control assurance simulation designed
for a fictional energy analytics organization.

The platform demonstrates how cybersecurity risks can
be translated into financial exposure, governance decisions,
control assurance conclusions and actionable audit findings.

Rather than treating cybersecurity as a purely technical
problem, GridBridge connects security weaknesses with
business consequences, management accountability and
risk-informed investment decisions.

## Key Assessment Results

| Assessment Metric | Result |
|---|---:|
| Enterprise risk scenarios | 15 |
| Modeled inherent annual loss | $4.44M |
| Modeled residual annual loss | $2.96M |
| Modeled treatment opportunity | $1.40M |
| Risks exceeding appetite | 14 of 15 |
| Risks requiring management escalation | 12 |
| Security controls assessed | 21 |
| Synthetic operating evidence population | 2,770 |
| Operating samples evaluated | 468 |
| Design and operating attributes assessed | 1,530 |
| Fully effective controls | 2 |
| Audit findings generated | 19 |
| Critical audit findings | 12 |
| Automated tests passed | 82 |

All results represent a synthetic assessment engagement.

## Project Documentation

- [Project Explanation](docs/GridBridge_Project_Explanation.pdf)
- [Results & Business Impact](docs/GridBridge_Results_and_Business_Impact.pdf)

The documentation includes assessment methodologies,
business implications, application architecture,
actual dashboard screenshots and validated results.

## Core GRC Capabilities

### 1. Enterprise Cyber Risk Management

- Structured enterprise risk register
- Threat, vulnerability and business impact analysis
- Risk ownership and treatment recommendations
- Inherent and residual risk quantification
- Business service exposure analysis

### 2. Quantitative Cyber Risk Analysis

- Annualized expected loss modeling
- Evidence-adjusted control effectiveness assumptions
- Monte Carlo loss simulation
- 95th and 99th percentile loss analysis
- Hypothetical security investment comparisons

### 3. Risk Governance and Management Oversight

- Risk appetite and tolerance assessment
- Management escalation requirements
- Risk decision authority assignment
- Risk acceptance and exception validation
- Expired approval and overdue review identification

### 4. Control Design and Operating Effectiveness

- Formal control testing plans
- Six-attribute design effectiveness assessment
- Reproducible operating evidence sampling
- Control-specific testing procedures
- Exception threshold analysis
- Evidence sufficiency considerations
- Overall control assurance conclusions

### 5. Audit Findings and Remediation

- Risk-informed finding prioritization
- Confirmed deficiencies and assurance gaps
- Business risk and financial exposure traceability
- Management accountability and remediation owners
- Target remediation deadlines
- Independent retesting requirements

### 6. Control and Evidence Traceability

- Security control inventory
- Indicative NIST CSF 2.0 mappings
- Individual audit workpaper inspection
- Evidence-to-control references
- Structured assessment report exports

## Interactive Workspaces

| Workspace | Business Purpose |
|---|---|
| Executive Command Center | Enterprise risk visibility |
| Risk Register | Risk assessment and treatment |
| Risk Governance Center | Appetite, tolerance and escalation |
| Risk Investigation | Individual risk analysis |
| Monte Carlo Stress Lab | Quantitative loss simulation |
| Control Assurance | Control testing and audit findings |
| Methods & Exports | Reproducible assessment reporting |

## Control Assurance Results

### Design Effectiveness

| Classification | Controls |
|---|---:|
| Effective Design | 7 |
| Design Deficiency | 7 |
| Insufficient Evidence | 7 |

### Operating Effectiveness

| Classification | Controls |
|---|---:|
| Effective | 2 |
| Ineffective | 16 |
| Inconclusive | 3 |

### Sample Testing

| Outcome | Samples |
|---|---:|
| Passed | 352 |
| Failed | 69 |
| Insufficient Evidence | 47 |
| Total | 468 |

Observed sample failure rate: 14.74%.

### Audit Findings

| Severity | Findings |
|---|---:|
| Critical | 12 |
| High | 4 |
| Medium | 3 |
| Low | 0 |

The assessment identifies 16 confirmed deficiencies
and 3 assurance gaps across 13 accountable owners.

## Methodology and Framework Alignment

The project demonstrates concepts relevant to:

- NIST Cybersecurity Framework 2.0
- NIST SP 800-30 risk assessment practices
- Enterprise Risk Management
- Risk appetite and tolerance governance
- IT audit and security control testing
- Risk-based remediation prioritization
- Quantitative cybersecurity risk analysis

Framework mappings are indicative.
Project-specific thresholds, severity classifications,
financial models and testing rules are fictional
organizational assumptions rather than prescribed
framework requirements.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Assessment and governance engines |
| Pandas | Structured data processing |
| NumPy | Quantitative risk calculations |
| Streamlit | Interactive application |
| Plotly | Risk and assurance visualization |
| CSV | Risk, control and evidence datasets |
| Pytest | Automated validation |

## Run Locally

From the repository root:

```bash
cd GridBridge-Cyber-Risk-Lab
python -m pip install -r requirements.txt
```

Generate synthetic operating evidence:

```bash
python scripts/generate_operating_evidence.py
```

Generate assessment reports:

```bash
python -m gridbridge.governance
python -m gridbridge.exceptions
python -m gridbridge.control_assessment
python -m gridbridge.audit_findings
```

Run the application:

```bash
python -m streamlit run app.py
```

Open:

http://localhost:8501

## Automated Testing

Run the complete test suite:

```bash
python -m pytest -q
```

Validated local results:

- Original risk engine: 12 tests
- Risk governance: 26 tests
- Control assurance: 44 tests
- Total: 82 passing tests

Tests cover risk calculations, governance classifications,
exception validation, sampling integrity, control testing,
audit finding generation and remediation requirements.

## Business Value

GridBridge demonstrates the ability to:

- Translate cybersecurity exposure into business risk.
- Communicate material risks to executive stakeholders.
- Establish risk-informed governance decisions.
- Evaluate security control design and operation.
- Distinguish confirmed deficiencies from assurance gaps.
- Develop prioritized audit findings.
- Establish remediation accountability.
- Produce reproducible and traceable GRC deliverables.

## Limitations

This project is an independent educational simulation.

All organizational information, evidence records,
financial exposures and assessment findings are synthetic.

The financial model is not empirically calibrated.
Sample testing does not establish statistical assurance
over the full population. Linked risk exposures may overlap.
The application does not represent an independent audit,
certification or regulatory compliance opinion.

## Author

**Sayee Mangesh Bandishte**

Cybersecurity Governance, Risk & Compliance

Portfolio: [sayee.dev](https://sayee.dev)

GitHub: [goofy-hacker](https://github.com/goofy-hacker)
