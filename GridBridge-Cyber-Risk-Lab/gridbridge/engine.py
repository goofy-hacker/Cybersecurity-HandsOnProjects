"""Transparent, assumption-driven cyber risk quantification for a synthetic lab.

No estimates in this package are actual observations from an organization.
References: NIST IR 8286 Rev. 1 and 8286A Rev. 1; NIST SP 800-30 Rev. 1.
The mathematical formulae are a *project-specific* interpretation, not NIST methods.
"""
from __future__ import annotations
from dataclasses import dataclass
import math
import numpy as np
import pandas as pd

REQUIRED = {
    'risk_id','scenario','business_service','risk_domain','threat','weakness',
    'business_impact','owner','status','treatment','annual_frequency',
    'mean_severity_usd','severity_sigma','preventive_effectiveness',
    'responsive_effectiveness','evidence_confidence','target_preventive',
    'target_responsive','annual_treatment_cost_usd','appetite_eal_usd',
    'control_ids','evidence_ids','csf_2_outcomes','due_date'
}
NUMERIC = {'annual_frequency','mean_severity_usd','severity_sigma','preventive_effectiveness',
           'responsive_effectiveness','evidence_confidence','target_preventive',
           'target_responsive','annual_treatment_cost_usd','appetite_eal_usd'}
FRACTIONS = {'preventive_effectiveness','responsive_effectiveness','evidence_confidence',
             'target_preventive','target_responsive'}


def validate_register(data: pd.DataFrame) -> pd.DataFrame:
    """Return a clean copy, or raise an actionable ValueError."""
    missing = REQUIRED - set(data.columns)
    if missing:
        raise ValueError('Missing required CSV columns: ' + ', '.join(sorted(missing)))
    frame = data.copy()
    if frame.empty:
        raise ValueError('Risk register is empty.')
    if frame['risk_id'].isna().any() or frame['risk_id'].astype(str).str.strip().eq('').any() or frame['risk_id'].astype(str).duplicated().any():
        raise ValueError('risk_id values must be nonempty and unique.')
    for col in NUMERIC:
        frame[col] = pd.to_numeric(frame[col], errors='coerce')
        if frame[col].isna().any() or not np.isfinite(frame[col].to_numpy(dtype=float)).all():
            raise ValueError(f'{col}: every row must contain a finite number.')
        if (frame[col] < 0).any():
            raise ValueError(f'{col}: values cannot be negative.')
    for col in FRACTIONS:
        if (frame[col] > 1).any():
            raise ValueError(f'{col}: use a fraction between 0 and 1.')
    if (frame['severity_sigma'] > 3).any():
        raise ValueError('severity_sigma must be <= 3 to avoid extreme model instability.')
    if (frame['mean_severity_usd'] <= 0).any():
        raise ValueError('mean_severity_usd must be > 0.')
    for col in REQUIRED - NUMERIC:
        if frame[col].isna().any():
            raise ValueError(f'{col}: blank values are not permitted.')
    return frame


def likelihood_rating(annual_frequency: float) -> int:
    # Probability of 1+ events in a year under a Poisson assumption.
    p = -math.expm1(-float(annual_frequency))
    return 1 if p < .02 else 2 if p < .10 else 3 if p < .25 else 4 if p < .50 else 5


def impact_rating(mean_severity_usd: float) -> int:
    value = float(mean_severity_usd)
    return 1 if value < 10_000 else 2 if value < 50_000 else 3 if value < 250_000 else 4 if value < 1_000_000 else 5


def tier(score: int) -> str:
    return 'Critical' if score >= 20 else 'High' if score >= 12 else 'Moderate' if score >= 6 else 'Low'


def calculate_register(data: pd.DataFrame) -> pd.DataFrame:
    f = validate_register(data)
    # Discount only the controls with evidence confidence; 100% claims unsupported by
    # evidence do not eliminate risk. All values are synthetic estimates.
    f['residual_frequency'] = f.annual_frequency * (1 - f.preventive_effectiveness * f.evidence_confidence)
    f['residual_mean_severity_usd'] = f.mean_severity_usd * (1 - f.responsive_effectiveness * f.evidence_confidence)
    f['inherent_eal_usd'] = f.annual_frequency * f.mean_severity_usd
    f['residual_eal_usd'] = f.residual_frequency * f.residual_mean_severity_usd
    f['target_frequency'] = f.annual_frequency * (1 - f.target_preventive * f.evidence_confidence)
    f['target_mean_severity_usd'] = f.mean_severity_usd * (1 - f.target_responsive * f.evidence_confidence)
    f['target_eal_usd'] = f.target_frequency * f.target_mean_severity_usd
    f['modeled_annual_benefit_usd'] = f.residual_eal_usd - f.target_eal_usd
    f['modeled_net_benefit_usd'] = f.modeled_annual_benefit_usd - f.annual_treatment_cost_usd
    f['likelihood_1_5'] = f.residual_frequency.map(likelihood_rating)
    f['impact_1_5'] = f.residual_mean_severity_usd.map(impact_rating)
    f['score_1_25'] = f.likelihood_1_5 * f.impact_1_5
    f['tier'] = f.score_1_25.map(tier)
    f['exceeds_appetite'] = f.residual_eal_usd > f.appetite_eal_usd
    f['appetite_ratio'] = f.residual_eal_usd / f.appetite_eal_usd.replace(0, np.nan)
    return f


def monte_carlo(data: pd.DataFrame, years: int = 10_000, seed: int = 42,
                common_shock: float = .35, target: bool = False) -> dict:
    """Simulate a portfolio's annual loss using Poisson frequency and lognormal severity.

    Optional *shared* annual lognormal shock creates positive dependence of counts
    across scenarios. Not a calibrated economic capital / VaR model.
    """
    if not 500 <= years <= 200_000:
        raise ValueError('years must be between 500 and 200,000.')
    if not 0 <= common_shock <= 1.5:
        raise ValueError('common_shock must be between 0 and 1.5.')
    f = calculate_register(data)
    rng = np.random.default_rng(seed)
    shared = rng.lognormal(-.5 * common_shock**2, common_shock, size=years)
    portfolio = np.zeros(years, dtype=float)
    per_scenario = {}
    for row in f.itertuples(index=False):
        rate = row.target_frequency if target else row.residual_frequency
        mean = row.target_mean_severity_usd if target else row.residual_mean_severity_usd
        if rate == 0 or mean == 0:
            per_scenario[row.risk_id] = 0.0
            continue
        counts = rng.poisson(rate * shared)
        # Lognormal parametrization uses E[severity]=mean, not median=mean.
        sigma = float(row.severity_sigma)
        mu = np.log(mean) - .5 * sigma**2
        event_max = int(counts.max())
        scenario_loss = np.zeros(years)
        # Vectorized per event-order: no large dense array allocation for rare events.
        for event_index in range(event_max):
            active = counts > event_index
            scenario_loss[active] += rng.lognormal(mu, sigma, active.sum())
        portfolio += scenario_loss
        per_scenario[row.risk_id] = float(scenario_loss.mean())
    return {
        'annual_losses': portfolio,
        'mean': float(portfolio.mean()),
        'p50': float(np.quantile(portfolio, .5)),
        'p90': float(np.quantile(portfolio, .9)),
        'p95': float(np.quantile(portfolio, .95)),
        'p99': float(np.quantile(portfolio, .99)),
        'prob_no_loss': float(np.mean(portfolio == 0)),
        'modeled_eal': float((f.target_eal_usd if target else f.residual_eal_usd).sum()),
        'per_scenario': per_scenario,
    }


def validate_mappings(risks: pd.DataFrame, controls: pd.DataFrame,
                      evidence: pd.DataFrame) -> pd.DataFrame:
    """Identify unmapped controls and evidence without confusing them with proof."""
    ctl = set(controls['control_id'].astype(str))
    evid = set(evidence['evidence_id'].astype(str))
    findings = []
    for r in risks.itertuples(index=False):
        c = [x.strip() for x in str(r.control_ids).split(';') if x.strip()]
        e = [x.strip() for x in str(r.evidence_ids).split(';') if x.strip()]
        bad_c = sorted(set(c) - ctl)
        bad_e = sorted(set(e) - evid)
        findings.append({'risk_id': r.risk_id, 'missing_control_ids': '; '.join(bad_c),
                         'missing_evidence_ids': '; '.join(bad_e),
                         'mapping_complete': not (bad_c or bad_e) and bool(c) and bool(e)})
    return pd.DataFrame(findings)
