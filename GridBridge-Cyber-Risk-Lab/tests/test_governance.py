"""
GridBridge 2.0 - Governance and Exception Assessment Tests.

All assessments use synthetic enterprise data.
"""

import pandas as pd
import pytest

from gridbridge.governance import (
    load_governance_policy,
    classify_risk,
    assess_risk_governance,
    governance_summary,
)

from gridbridge.exceptions import assess_exceptions


# Risk appetite and tolerance boundary testing

@pytest.mark.parametrize(
    "ratio, expected",
    [
        (0.0, "Within Appetite"),
        (0.99, "Within Appetite"),
        (1.0, "Within Appetite"),
        (1.01, "Above Appetite"),
        (1.25, "Above Appetite"),
        (1.26, "Outside Tolerance"),
        (2.0, "Outside Tolerance"),
        (2.01, "Critical Exposure"),
        (5.0, "Critical Exposure"),
    ],
)
def test_governance_boundaries(ratio, expected):

    policy = load_governance_policy()
    result = classify_risk(ratio, policy)

    assert result["governance_classification"] == expected


def test_negative_ratio_rejected():

    policy = load_governance_policy()

    with pytest.raises(ValueError):
        classify_risk(-0.5, policy)


def test_missing_ratio_rejected():

    policy = load_governance_policy()

    with pytest.raises(ValueError):
        classify_risk(float("nan"), policy)


# Enterprise governance assessment

def test_total_risk_scenarios():

    assessment = assess_risk_governance()

    assert len(assessment) == 15


def test_governance_distribution():

    assessment = assess_risk_governance()
    summary = governance_summary(assessment)

    assert summary["within_appetite"] == 1
    assert summary["above_appetite"] == 2
    assert summary["outside_tolerance"] == 2
    assert summary["critical_exposure"] == 10


def test_escalation_requirements():

    assessment = assess_risk_governance()
    summary = governance_summary(assessment)

    assert summary["escalation_required"] == 12


def test_financial_appetite_excess():

    assessment = assess_risk_governance()
    summary = governance_summary(assessment)

    assert summary["total_appetite_excess_usd"] == pytest.approx(
        1695066.25, abs=0.02
    )

    assert summary["total_tolerance_excess_usd"] == pytest.approx(
        1411330.86, abs=0.02
    )


def test_governance_authority():

    assessment = assess_risk_governance()

    counts = assessment["approval_authority"].value_counts()

    assert counts["Executive Risk Committee"] == 10
    assert counts["CISO"] == 2
    assert counts["Business Service Owner"] == 2
    assert counts["Risk Owner"] == 1


def test_nonnegative_exposure_excess():

    assessment = assess_risk_governance()

    assert (assessment["appetite_excess_usd"] >= 0).all()
    assert (assessment["tolerance_excess_usd"] >= 0).all()


def test_invalid_appetite_rejected():

    risks = assess_risk_governance()
    risks.loc[risks.index[0], "appetite_eal_usd"] = 0

    with pytest.raises(ValueError):
        assess_risk_governance(risks)


# Risk acceptance and exception validation

def test_exception_record_count():

    assessment = assess_exceptions(
        as_of="2026-12-02"
    )

    assert len(assessment) == 6


def test_exception_status_distribution():

    assessment = assess_exceptions(
        as_of="2026-12-02"
    )

    counts = assessment["validation_status"].value_counts()

    assert counts["Awaiting Decision"] == 2
    assert counts["Policy Violation"] == 1
    assert counts["Expired"] == 1
    assert counts["Valid Approval"] == 1
    assert counts["Rejected"] == 1


def test_total_policy_findings():

    assessment = assess_exceptions(
        as_of="2026-12-02"
    )

    assert assessment["finding_count"].sum() == 4


def test_expired_exception():

    assessment = assess_exceptions(
        as_of="2026-12-02"
    )

    exception = assessment.loc[
        assessment["exception_id"] == "EX-004"
    ].iloc[0]

    assert exception["validation_status"] == "Expired"

    assert "Exception expired" in exception["policy_findings"]

    assert "Risk review overdue" in exception["policy_findings"]


def test_review_interval_violation():

    assessment = assess_exceptions(
        as_of="2026-12-02"
    )

    exception = assessment.loc[
        assessment["exception_id"] == "EX-001"
    ].iloc[0]

    assert exception["validation_status"] == "Policy Violation"

    assert "Review interval exceeds policy" in exception["policy_findings"]


def test_valid_risk_acceptance():

    assessment = assess_exceptions(
        as_of="2026-12-02"
    )

    exception = assessment.loc[
        assessment["exception_id"] == "EX-005"
    ].iloc[0]

    assert exception["validation_status"] == "Valid Approval"

    assert exception["finding_count"] == 0


def test_future_exception_expiration():

    assessment = assess_exceptions(
        as_of="2026-12-21"
    )

    exception = assessment.loc[
        assessment["exception_id"] == "EX-001"
    ].iloc[0]

    assert exception["validation_status"] == "Expired"


def test_risk_classification_changes_with_exposure():

    risks = assess_risk_governance()

    risks.loc[
        risks["risk_id"] == "R-001",
        "annual_frequency"
    ] = 0.05

    assessment = assess_risk_governance(risks)

    risk = assessment.loc[
        assessment["risk_id"] == "R-001"
    ].iloc[0]

    assert risk["governance_classification"] == "Within Appetite"
