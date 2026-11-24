# Technical Architecture

## Operational design

The application is intentionally **offline-first**. Streamlit runs on localhost and reads CSV fixtures from `data/`. There is no backend server account, public API, persistent database, authentication service, third-party telemetry, or automated retrieval of real company information. Uploaded CSVs stay in the Streamlit session in memory; downloaded revisions can be manually committed to Git.

## Modules

- `app.py`: navigation, Plotly visualizations, controls, file ingestion and downloads.
- `gridbridge/engine.py`: pure functions for validating risk records, scoring, calculating modeled loss, running stochastic loss simulation and checking evidence identifiers.
- `gridbridge/report.py`: deterministic reporting entrypoint for Git/CI and review.
- `data/`: mutually linked scenario, control and evidence CSVs.
- `tests/`: automated regression and model-invariant tests.

## Security design choices

- Only use fictional test data and no user-provided secrets.
- Reject malformed numeric inputs, negative counts/costs and out-of-range efficacy values.
- Stable random seeds support reproducible demonstrations.
- Avoid hidden formulas and disclose all assumptions.
- Explicitly distinguish source evidence from illustrative evidence requests.
- Interactive edits do not silently overwrite the committed source files.

## Reproducibility protocol

1. Clone/download the repository at a known Git commit.
2. Create a Python 3.11/3.12 venv and install requirements.
3. Run `python -m pytest -q`.
4. Run `python -m gridbridge.report` to regenerate the executive decision brief.
5. Run `python -m streamlit run app.py` and compare portfolio summary metrics.
6. Export a changed register and document changed assumptions in a separate commit.

## Recommended extension to other portfolio projects

Later projects can import `data/risks.csv`, `data/controls.csv`, and `data/evidence.csv` as a common fictional baseline, with separate Git repositories and dashboard apps for third-party risk, audit planning, privacy, cyber resilience, AI risk and compliance engineering. Define versioned data schemas to prevent accidental drift between projects.
