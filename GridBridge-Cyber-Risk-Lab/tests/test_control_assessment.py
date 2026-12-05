"""
GridBridge 2.0 - Control Assurance Tests

Validates synthetic audit scope, sampling integrity,
control effectiveness and risk-informed audit findings.
"""

import pandas as pd
import pytest

from gridbridge.control_assessment import (
    DATA_DIR,
    DESIGN_CRITERIA,
    OPERATING_CRITERIA,
    assess_design,
    assess_controls,
    assessment_summary,
    overall_conclusion,
    validate_results,
)

from gridbridge.audit_findings import (
    generate_findings,
    findings_summary,
    REMEDIATION_TARGETS,
)


@pytest.fixture(scope="module")
def assessment_data():
    return assess_controls()


@pytest.fixture(scope="module")
def findings_data():
    return generate_findings()


# ============================================================
# ASSESSMENT SCOPE AND SAMPLING INTEGRITY
# ============================================================

def test_control_scope(assessment_data):
    assessment, samples = assessment_data
    assert len(assessment) == 21


def test_population_scope(assessment_data):
    assessment, samples = assessment_data
    assert assessment["population_size"].sum() == 2770


def test_planned_sample_scope(assessment_data):
    assessment, samples = assessment_data
    assert assessment["planned_sample_size"].sum() == 468


def test_completed_sample_scope(assessment_data):
    assessment, samples = assessment_data
    assert len(samples) == 468


def test_critical_control_scope(assessment_data):
    assessment, samples = assessment_data
    assert (assessment["critical_control"] == "Yes").sum() == 19


def test_unique_sample_identifiers(assessment_data):
    assessment, samples = assessment_data
    assert samples["operating_evidence_id"].is_unique


def test_sampling_plan_completion(assessment_data):
    assessment, samples = assessment_data

    assert (
        assessment["samples_tested"]
        == assessment["planned_sample_size"]
    ).all()


def test_sample_population_traceability(assessment_data):
    assessment, samples = assessment_data

    population = pd.read_csv(
        DATA_DIR / "operating_evidence_population.csv"
    )

    assert samples["operating_evidence_id"].isin(
        population["operating_evidence_id"]
    ).all()


def test_sample_selection_integrity(assessment_data):
    assessment, samples = assessment_data

    population = pd.read_csv(
        DATA_DIR / "operating_evidence_population.csv"
    )

    selected = population[
        population["selected_for_testing"] == "Yes"
    ]

    assert set(samples["operating_evidence_id"]) == set(
        selected["operating_evidence_id"]
    )


def test_sample_attribute_integrity(assessment_data):
    assessment, samples = assessment_data

    population = pd.read_csv(
        DATA_DIR / "operating_evidence_population.csv"
    )

    columns = [
        "operating_evidence_id",
        "control_id",
        "test_id",
        "criterion_1",
        "result_1",
        "criterion_2",
        "result_2",
        "criterion_3",
        "result_3",
    ]

    source = population[
        population["operating_evidence_id"].isin(
            samples["operating_evidence_id"]
        )
    ]

    actual = samples[columns].sort_values(
        "operating_evidence_id"
    ).reset_index(drop=True)

    expected = source[columns].sort_values(
        "operating_evidence_id"
    ).reset_index(drop=True)

    pd.testing.assert_frame_equal(actual, expected)


# ============================================================
# DESIGN EFFECTIVENESS
# ============================================================

def test_design_assessment_scope():
    design = assess_design()
    assert len(design) == 21


def test_design_attribute_count():
    design = assess_design()
    assert len(design) * len(DESIGN_CRITERIA) == 126


def test_design_classification_distribution():
    design = assess_design()

    counts = design["design_conclusion"].value_counts()

    assert counts["Effective Design"] == 7
    assert counts["Design Deficiency"] == 7
    assert counts["Insufficient Evidence"] == 7


def test_design_failure_precedence():
    design = assess_design()

    failed = design[design["design_fail_count"] > 0]

    assert (
        failed["design_conclusion"] == "Design Deficiency"
    ).all()


def test_unknown_design_evidence_not_passed():
    design = assess_design()

    unknown = design[
        (design["design_fail_count"] == 0)
        & (design["design_unknown_count"] > 0)
    ]

    assert (
        unknown["design_conclusion"] == "Insufficient Evidence"
    ).all()


def test_invalid_assessment_value_rejected():
    data = pd.DataFrame({
        "result_1": ["Pass", "Invalid"]
    })

    with pytest.raises(ValueError):
        validate_results(data, ["result_1"])


# ============================================================
# OPERATING EFFECTIVENESS
# ============================================================

def test_operating_attribute_count(assessment_data):
    assessment, samples = assessment_data

    assert len(samples) * len(OPERATING_CRITERIA) == 1404


def test_sample_outcomes_reconcile(assessment_data):
    assessment, samples = assessment_data

    totals = (
        assessment["passed_samples"]
        + assessment["failed_samples"]
        + assessment["unknown_samples"]
    )

    assert (
        totals == assessment["samples_tested"]
    ).all()


def test_failed_attribute_precedence(assessment_data):
    assessment, samples = assessment_data

    failed = samples[
        samples["attribute_fail_count"] > 0
    ]

    assert (
        failed["sample_conclusion"] == "Fail"
    ).all()


def test_unknown_evidence_not_passed(assessment_data):
    assessment, samples = assessment_data

    unknown = samples[
        (samples["attribute_fail_count"] == 0)
        & (samples["attribute_unknown_count"] > 0)
    ]

    assert (
        unknown["sample_conclusion"]
        == "Insufficient Evidence"
    ).all()


def test_exception_rate_calculation(assessment_data):
    assessment, samples = assessment_data

    for _, control in assessment.iterrows():

        expected = (
            control["failed_samples"]
            / control["samples_tested"]
        )

        assert control["observed_exception_rate"] == pytest.approx(
            expected
        )


def test_threshold_breach_is_ineffective(assessment_data):
    assessment, samples = assessment_data

    breached = assessment[
        assessment["observed_exception_rate"]
        > assessment["max_exception_rate"]
    ]

    assert (
        breached["operating_conclusion"] == "Ineffective"
    ).all()


def test_missing_evidence_prevents_effective_rating(
    assessment_data
):
    assessment, samples = assessment_data

    incomplete = assessment[
        assessment["unknown_samples"] > 0
    ]

    assert (
        incomplete["operating_conclusion"] != "Effective"
    ).all()


def test_effective_controls_meet_operating_criteria(
    assessment_data
):
    assessment, samples = assessment_data

    effective = assessment[
        assessment["operating_conclusion"] == "Effective"
    ]

    assert (effective["unknown_samples"] == 0).all()
    assert (effective["untested_samples"] == 0).all()

    assert (
        effective["observed_exception_rate"]
        <= effective["max_exception_rate"]
    ).all()


# ============================================================
# OVERALL ASSURANCE DECISION MATRIX
# ============================================================

@pytest.mark.parametrize(
    "design, operating, expected",
    [
        (
            "Effective Design",
            "Effective",
            "Effective"
        ),
        (
            "Effective Design",
            "Ineffective",
            "Operating Deficiency"
        ),
        (
            "Design Deficiency",
            "Effective",
            "Design Deficiency"
        ),
        (
            "Design Deficiency",
            "Ineffective",
            "Design & Operating Deficiency"
        ),
        (
            "Effective Design",
            "Inconclusive",
            "Insufficient Assurance"
        ),
        (
            "Insufficient Evidence",
            "Effective",
            "Insufficient Assurance"
        ),
        (
            "Insufficient Evidence",
            "Ineffective",
            "Operating Deficiency"
        ),
        (
            "Insufficient Evidence",
            "Inconclusive",
            "Insufficient Assurance"
        ),
        (
            "Design Deficiency",
            "Inconclusive",
            "Design Deficiency"
        ),
    ],
)
def test_overall_assurance_matrix(
    design, operating, expected
):
    assert overall_conclusion(design, operating) == expected


# ============================================================
# AUDIT FINDINGS AND REMEDIATION
# ============================================================

def test_findings_cover_ineffective_controls(
    assessment_data, findings_data
):
    assessment, samples = assessment_data

    expected = assessment[
        assessment["overall_conclusion"] != "Effective"
    ]

    assert set(findings_data["control_id"]) == set(
        expected["control_id"]
    )


def test_unique_finding_identifiers(findings_data):
    assert findings_data["finding_id"].is_unique


def test_valid_finding_severity(findings_data):
    assert findings_data["severity"].isin(
        ["Critical", "High", "Medium", "Low"]
    ).all()


def test_finding_types(findings_data):
    assert findings_data["finding_type"].isin(
        ["Confirmed Deficiency", "Assurance Gap"]
    ).all()


def test_remediation_ownership(findings_data):
    assert findings_data["remediation_owner"].notna().all()


def test_remediation_target_policy(findings_data):

    for _, finding in findings_data.iterrows():

        assert finding["target_days"] == REMEDIATION_TARGETS[
            finding["severity"]
        ]


def test_remediation_deadline_calculation(findings_data):

    for _, finding in findings_data.iterrows():

        identified = pd.Timestamp(
            finding["identified_date"]
        )

        due = pd.Timestamp(
            finding["target_remediation_date"]
        )

        assert (due - identified).days == finding["target_days"]


def test_finding_closure_requirements(findings_data):

    assert findings_data[
        "validation_requirement"
    ].notna().all()


def test_evidence_reference_integrity(
    assessment_data, findings_data
):
    assessment, samples = assessment_data

    evidence = pd.read_csv(
        DATA_DIR / "evidence.csv"
    )

    valid_references = set(evidence["evidence_id"])

    valid_references.update(
        samples["operating_evidence_id"]
    )

    for references in findings_data["evidence_references"]:

        for reference in references.split(";"):

            assert reference in valid_references


def test_findings_summary_reconciliation(findings_data):
    summary = findings_summary(findings_data)

    assert summary["total_findings"] == (
        summary["critical_findings"]
        + summary["high_findings"]
        + summary["medium_findings"]
        + summary["low_findings"]
    )

    assert summary["total_findings"] == (
        summary["confirmed_deficiencies"]
        + summary["assurance_gaps"]
    )


def test_assessment_summary_reconciliation(assessment_data):
    assessment, samples = assessment_data

    summary = assessment_summary(
        assessment, samples
    )

    assert summary["samples_tested"] == (
        summary["passed_samples"]
        + summary["failed_samples"]
        + summary["unknown_samples"]
    )
