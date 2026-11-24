# GridBridge · Cyber Risk Intelligence Lab

**A locally runnable, interactive GRC engineering case study**  
Python · Streamlit · Pandas · Plotly · NumPy · Pytest · GitHub Actions

> **Fictional case study:** GridBridge Energy Analytics is not a real organization. Every asset, assessment, control statement, severity estimate, review date, and evidence request is synthesized for education. This repository is not a completed professional audit, actual control assessment, official NIST implementation, or validated financial loss model.

## Why this exists

GRC is more than checkboxes. This project turns a cybersecurity risk register into an inspectable decision-support system: 15 fully specified risk scenarios, 21 mapped controls, 21 evidence records, financial scenario analysis, explicit uncertainty assumptions, and automated reporting. The goal is to demonstrate how *risk analysts, engineering, and leadership* can use a common body of traceable evidence and assumptions.

The model follows the **risk-management concepts** in NIST IR 8286 Rev. 1, IR 8286A Rev. 1 (both finalized December 2025), NIST SP 800-30 Rev. 1, and NIST CSF 2.0. **The project-specific equations, scores, thresholds, and confidence values are not NIST-prescribed formulas.**

## Local quickstart · Windows PowerShell

Requires **Python 3.11 or 3.12** and a browser. No cloud subscription, API token, database, or internet connection is required after Python dependencies are installed.

```powershell
cd gridbridge-cyber-risk-lab
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Then open **http://localhost:8501** if the browser does not open automatically. Press `Ctrl+C` to stop. If PowerShell script execution is restricted, use the command prompt launcher `scripts\run_windows.bat` instead; it creates the environment and installs dependencies.

**macOS / Linux**

```bash
cd gridbridge-cyber-risk-lab
bash scripts/run_unix.sh
```

> The Streamlit service runs on your own machine. A standard local Streamlit development server is **not** intended for public production hosting or multi-user access. Do not upload real company or customer data to a portfolio demo.

## Pages in the interactive dashboard

| Workspace | What you can investigate |
|---|---|
| Executive Command Center | Expected annual loss, limits, business service exposure, ranked scenarios, heat map |
| Risk Register | Filter and edit assumed event rates, severities, controls, confidence and appetite; export CSV |
| Risk Investigation | Trace a threat to a weakness, consequence, accountable owner, controls and sample evidence; run what-if sliders |
| Monte Carlo Stress Lab | Simulate Poisson loss events, lognormal severity, common annual threat shock, extreme-loss percentiles, proposed interventions |
| Control Assurance | Inspect cross-references across the register, controls and evidence samples; detect broken references |
| Methods & Exports | Review calculation assumptions and download risk metrics and mapping checks |

## Data lineage and program logic

```mermaid
flowchart LR
    A[Business services and threat scenarios] --> B[Risk register CSV]
    C[Control inventory] --> D[Control and evidence mappings]
    E[Synthetic evidence request files] --> D
    B --> F[Python risk engine]
    D --> F
    F --> G[Qualitative scores and expected loss]
    F --> H[Monte Carlo simulation]
    G --> I[Interactive Streamlit dashboard]
    H --> I
    F --> J[Automated management brief]
```

## Risk model in brief

- Inherent annual expected loss = `annual_frequency × mean_severity_usd`.
- Residual frequency = `annual_frequency × (1 − preventive_effectiveness × evidence_confidence)`.
- Residual mean severity = `mean_severity_usd × (1 − responsive_effectiveness × evidence_confidence)`.
- Residual expected loss = `residual frequency × residual mean severity`.
- Proposed scenario uses target efficacy and unchanged evidence confidence (no unearned assurance claims).
- Annual simulation draws a shared annual lognormal threat factor, Poisson event counts for each risk, and lognormal loss severity per event.

See [METHODOLOGY.md](docs/METHODOLOGY.md) for units, ordinal thresholds, assumptions, design tradeoffs and limitations.

## Automated analysis and reproducibility

```bash
python -m pytest -q
python -m gridbridge.report
python -m gridbridge.report --data data/risks.csv --out outputs/my_brief.md
```

The report command writes `outputs/executive_brief.md` and `outputs/executive_brief.json`. A sample outcome from the synthetic scenario is provided in [docs/EXECUTIVE_BRIEF.md](docs/EXECUTIVE_BRIEF.md). GitHub Actions executes the unit tests after push and pull requests.

## Repository organization

```text
app.py                         Streamlit UI (six interactive workspaces)
gridbridge/engine.py            Input validation, ratings, EAL, stress simulation
gridbridge/report.py            Deterministic Markdown + JSON management briefs
data/risks.csv                  15 synthetic cyber risk scenarios
data/controls.csv               21 control inventory entries
data/evidence.csv               21 example evidence records
docs/CASE_STUDY.md              Risk decisions and analytical narrative
docs/METHODOLOGY.md             Model design, uncertainty, warnings
docs/THREAT_MODEL.md            Assets, trust boundaries, scenario reasoning
docs/ARCHITECTURE.md            Technical architecture and dataflow
docs/EXECUTIVE_BRIEF.md         Generated example leadership brief
docs/evidence_samples/          21 explicitly fictional evidence-request templates
tests/test_engine.py            Unit, property and Monte Carlo checks
.github/workflows/ci.yml        Continuous integration
```

## GitHub publishing

Create a new empty public repository named `gridbridge-cyber-risk-lab`, then from the project folder:

```bash
git init
git add .
git commit -m "Build local interactive cyber risk intelligence lab"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/gridbridge-cyber-risk-lab.git
git push -u origin main
```

Replace `YOUR_USERNAME` with your own account name. The remote URL does **not** exist until you create the repository. Never commit real system logs, customer data, proprietary policies, secrets, personal access tokens, or private vendor assessment results.

## Suggested portfolio summary

> Developed GridBridge, a reproducible cyber risk intelligence laboratory combining Python-based risk quantification, evidence-aware control analysis, Monte Carlo tail-risk stress testing, automated executive reporting, and an interactive Streamlit dashboard. Demonstrates application of NIST-aligned risk-management concepts through a synthetic energy-analytics enterprise case study.

The description intentionally distinguishes demonstrated software skills from any real-world audit certification or assurance work.

## Reference material

- [NIST IR 8286 Rev. 1 (2025)](https://csrc.nist.gov/pubs/ir/8286/r1/final)
- [NIST IR 8286A Rev. 1 (2025)](https://csrc.nist.gov/pubs/ir/8286/a/r1/final)
- [NIST SP 800-30 Rev. 1](https://csrc.nist.gov/pubs/sp/800/30/r1/final)
- [NIST Cybersecurity Framework 2.0](https://www.nist.gov/cyberframework)
- [Streamlit local installation documentation](https://docs.streamlit.io/get-started/installation/command-line)

## License

MIT License. Portfolio lab by Sayee Bandishte; synthetic demonstration software and data.

**Ten-project local roadmap:** [docs/PROJECT_ROADMAP.md](docs/PROJECT_ROADMAP.md)

## Instant offline preview

Open [`preview/offline_dashboard.html`](preview/offline_dashboard.html) with Chrome, Edge, or Firefox. The HTML bundles its own Plotly code; it needs **no installation and no network access**. It supports business service filters, independent prevention/response/evidence sensitivity sliders, quantitative charts, a heat map, ranked appetite breaches, and a risk investigation panel. It is an introductory **read-only** demo; the Streamlit app has the full editable register, Monte Carlo stress testing, CSV exports, and control-assurance views.
