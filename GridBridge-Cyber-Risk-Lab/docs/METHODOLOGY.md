# Methodology · Risk Measurement and Model Governance

## 1. Objective and boundaries

The lab is an illustrative, scenario-based cybersecurity risk register for a fictional 180-person energy analytics company. Its purpose is transparent quantitative reasoning under assumptions, not faithful replication of a specific risk methodology or proof of operational control effectiveness.

It draws conceptual inspiration from NIST SP 800-30 Rev. 1, NIST IR 8286 Rev. 1 and IR 8286A Rev. 1, and NIST CSF 2.0. NIST does **not** endorse these probability cutoffs, equations, severity distributions, or subjective confidence multipliers.

## 2. Risk identification

Each risk statement should specify an actor/event, exposed asset or service, a vulnerability or control weakness, plausible business consequences, accountable owner, risk tolerance and response. Counterfactual controls should connect to a testable hypothesis about whether frequency or severity changes, rather than blanket 'risk mitigation' labels.

## 3. Annual frequency vs event probability

`annual_frequency` is a synthetic **expected number of loss events per year** (Poisson rate λ), not always a probability; it can exceed 1. Probability of at least one event is `1 - exp(-λ)`.

Ordinal likelihood rating for the dashboard (locally defined):

| Annual probability of at least one event | Rating |
|---|---:|
| < 2% | 1 |
| 2–<10% | 2 |
| 10–<25% | 3 |
| 25–<50% | 4 |
| ≥ 50% | 5 |

Ordinal impact rating is based on assumed mean **single-event** loss:

| Mean single-event loss | Rating |
|---|---:|
| < $10,000 | 1 |
| $10,000–< $50,000 | 2 |
| $50,000–< $250,000 | 3 |
| $250,000–< $1,000,000 | 4 |
| ≥ $1,000,000 | 5 |

Qualitative score = likelihood × impact. Local thresholds: Low 1–5, Moderate 6–11, High 12–19, Critical 20–25. Ordinal values **must not** be interpreted as a calibrated monetary metric.

## 4. Expected loss and residual assumptions

- Inherent EAL = λ × mean event loss.
- Residual λ = λ × (1 − preventive_effectiveness × evidence_confidence).
- Residual mean loss = inherent mean loss × (1 − responsive_effectiveness × evidence_confidence).
- Residual EAL = residual λ × residual mean loss.

`preventive_effectiveness` reduces event frequency; `responsive_effectiveness` reduces severity conditional on an event. `evidence_confidence` is an analyst-selected evidence reliability **proxy**, *not* a statistical confidence interval or substitute for testing. The multiplicative structure is a teaching choice and risks understating controls' interactions. A value of 0 confidence collapses the estimate to inherent expected loss, intentionally making unsupported claims visible.

The proposed treatment case replaces baseline efficacy with target efficacy while holding confidence constant. This is a counterfactual plan, not evidence the treatment works. Treatment-cost and EAL benefits use annual dollars; one-time capital costs and discounting are **not included**. The `modeled_net_benefit_usd` column is therefore a rough prioritization heuristic, not an NPV or ROI guarantee.

## 5. Frequency/severity loss simulations

For each synthetic year, draw common factor `Z ~ LogNormal(-β²/2, β)` (expected value 1); draw scenario event counts `N_i ~ Poisson(λ_i × Z)`; draw `N_i` losses `L_ij ~ LogNormal(log(mean_i) - sigma_i²/2, sigma_i)`; sum event amounts across scenarios.

The common factor produces positive dependence in event counts, controlled by β, and is not a fitted statistical correlation. Severity tails are scenario-specific via `severity_sigma`. The annual 95th and 99th percentiles refer to the simulated one-year loss *distribution*, **not a confidence interval** for the estimated mean. Increase years and check seed sensitivity to reduce simulation noise. Do not infer actual probability of a cybersecurity event, insurance loss, capital adequacy or breach cost from this fictitious data.

## 6. Evidence assurance and mapping

The evidence folder contains requests for evidence rather than fabricated screenshots. Files explicitly declare that no production capture, sample or independent validation took place. A successful mapping integrity check means identifiers refer to known records, **not** that control design/operation is effective.

An actual audit-support workflow would require (1) documented population, (2) risk-based selection, (3) source-system export, (4) provenance and timestamp, (5) sample validation, (6) exceptions, (7) owner confirmation, and (8) follow-up/retest.

CSF control outcome tags in this repository are *indicative portfolio mappings*, not formal verified control crosswalks. Check exact current CSF 2.0 subcategory text and control suitability in any live program.

## 7. Critical analytical limitations

1. **Calibration:** no empirical incident frequency/severity calibration or ground truth.
2. **Risk overlap:** scenarios may share a root cause, loss event, asset or vendor; summing EAL risks double counting.
3. **Control dependencies:** the engine assumes efficacy multipliers and does not model conflicting mitigations or cascading failure.
4. **Loss scope:** reputational loss, indirect customer impact, legal uncertainty and tail dependence could be materially different.
5. **Assurance:** confidence values are a hypothetical weighting mechanism, not validated evidence scores.
6. **Governance:** risk appetite values are fictional; real appetite needs documented decision rights and approval.
7. **Model risk:** run scenario sensitivity, independent challenge and post-event backtesting before operational use.
8. **Cyber-physical boundary:** DER telemetry affects analytics quality here; the fictitious firm does not directly control grid dispatch.

## 8. Advanced next iterations

Add Bayesian frequency updates using event counts, evidence timestamps/expiry tracking, asset/dependency graphs, common-cause event enumeration, scenario-specific insurance terms, calibrated severity distributions, and signed report provenance. These are next-stage enhancements, not claims about the current release.
