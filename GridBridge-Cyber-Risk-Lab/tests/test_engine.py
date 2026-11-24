from pathlib import Path
import numpy as np
import pandas as pd
import pytest
from gridbridge.engine import (calculate_register, validate_register, monte_carlo,
                               likelihood_rating, impact_rating, validate_mappings)
ROOT = Path(__file__).resolve().parents[1]

@pytest.fixture
def risk_data():
    return pd.read_csv(ROOT/'data'/'risks.csv')


def test_sample_register_valid(risk_data):
    assert len(validate_register(risk_data)) == 15


def test_scores_are_bounded(risk_data):
    r = calculate_register(risk_data)
    assert r.score_1_25.between(1,25).all()
    assert set(r.tier) <= {'Low','Moderate','High','Critical'}


def test_no_control_means_inherent_equals_residual(risk_data):
    d=risk_data.head(1).copy()
    d['preventive_effectiveness']=0
    d['responsive_effectiveness']=0
    r=calculate_register(d).iloc[0]
    assert r.residual_eal_usd == pytest.approx(r.inherent_eal_usd)


def test_no_evidence_means_no_claimed_risk_reduction(risk_data):
    d=risk_data.head(1).copy()
    d['evidence_confidence']=0
    r=calculate_register(d).iloc[0]
    assert r.residual_eal_usd == pytest.approx(r.inherent_eal_usd)


def test_controls_reduce_or_maintain_expected_loss(risk_data):
    r=calculate_register(risk_data)
    assert (r.residual_eal_usd <= r.inherent_eal_usd).all()
    assert (r.target_eal_usd <= r.residual_eal_usd).all()


def test_target_annual_benefit_uses_correct_formula(risk_data):
    r=calculate_register(risk_data)
    assert np.allclose(r.modeled_annual_benefit_usd,r.residual_eal_usd-r.target_eal_usd)


def test_validation_rejects_bad_controls(risk_data):
    d=risk_data.copy()
    d.loc[0,'evidence_confidence']=1.2
    with pytest.raises(ValueError,match='evidence_confidence'):
        validate_register(d)


def test_validation_rejects_duplicate_ids(risk_data):
    d=risk_data.copy()
    d.loc[0,'risk_id']=d.loc[1,'risk_id']
    with pytest.raises(ValueError,match='risk_id'):
        validate_register(d)


def test_control_evidence_references_exist(risk_data):
    c=pd.read_csv(ROOT/'data'/'controls.csv')
    e=pd.read_csv(ROOT/'data'/'evidence.csv')
    m=validate_mappings(risk_data,c,e)
    assert m.mapping_complete.all()


def test_monte_carlo_is_reproducible(risk_data):
    a=monte_carlo(risk_data,years=1000,seed=17)
    b=monte_carlo(risk_data,years=1000,seed=17)
    assert np.array_equal(a['annual_losses'],b['annual_losses'])


def test_monte_carlo_mean_matches_theory_reasonably(risk_data):
    sim=monte_carlo(risk_data,years=30000,seed=7)
    # Heavy-tailed losses warrant a broad tolerance; reproducible seed.
    assert abs(sim['mean']/sim['modeled_eal']-1) < .15


def test_ratings_are_monotonic():
    assert [likelihood_rating(x) for x in [.001,.03,.2,.5,1.5]] == [1,2,3,4,5]
    assert [impact_rating(x) for x in [1,30000,100000,500000,2500000]] == [1,2,3,4,5]
