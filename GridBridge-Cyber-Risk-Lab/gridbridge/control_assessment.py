"""
GridBridge 2.0 - Control Effectiveness Assessment

Evaluates synthetic design workpapers and operating
effectiveness samples using documented audit criteria.

All assessments are fictional portfolio simulations.
"""

from pathlib import Path
import pandas as pd


BASE = Path(__file__).resolve().parents[1]
DATA_DIR = BASE / "data"
OUTPUT_DIR = BASE / "outputs"


DESIGN_CRITERIA = [
    "objective_defined",
    "ownership_defined",
    "frequency_defined",
    "procedure_documented",
    "exception_handling_defined",
    "evidence_requirements_defined"
]

OPERATING_CRITERIA = [
    "result_1",
    "result_2",
    "result_3"
]

VALID_RESULTS = {
    "Pass",
    "Fail",
    "Unknown"
}


def validate_results(data, columns):

    for column in columns:

        invalid = ~data[column].isin(VALID_RESULTS)

        if invalid.any():

            raise ValueError(
                f"Invalid assessment result in {column}"
            )


def assess_design():

    design = pd.read_csv(
        DATA_DIR / "control_design_assessment.csv"
    )

    validate_results(
        design,
        DESIGN_CRITERIA
    )

    if design["control_id"].duplicated().any():

        raise ValueError(
            "Duplicate control design workpapers"
        )

    design["design_pass_count"] = (
        design[DESIGN_CRITERIA] == "Pass"
    ).sum(axis=1)

    design["design_fail_count"] = (
        design[DESIGN_CRITERIA] == "Fail"
    ).sum(axis=1)

    design["design_unknown_count"] = (
        design[DESIGN_CRITERIA] == "Unknown"
    ).sum(axis=1)

    conclusions = []
    failed_criteria = []

    for _, row in design.iterrows():

        failures = [
            criterion.replace("_", " ").title()
            for criterion in DESIGN_CRITERIA
            if row[criterion] == "Fail"
        ]

        if row["design_fail_count"] > 0:

            conclusion = "Design Deficiency"

        elif row["design_unknown_count"] > 0:

            conclusion = "Insufficient Evidence"

        else:

            conclusion = "Effective Design"

        conclusions.append(conclusion)

        failed_criteria.append(
            "; ".join(failures)
            if failures
            else "None"
        )

    design["design_conclusion"] = conclusions

    design["failed_design_criteria"] = (
        failed_criteria
    )

    return design


def assess_operating():

    plan = pd.read_csv(
        DATA_DIR / "control_test_plan.csv"
    )

    samples = pd.read_csv(
        DATA_DIR / "operating_test_samples.csv"
    )

    population = pd.read_csv(
        DATA_DIR / "operating_evidence_population.csv"
    )

    validate_results(
        samples,
        OPERATING_CRITERIA
    )

    if plan["control_id"].duplicated().any():

        raise ValueError(
            "Duplicate control testing plans"
        )

    if samples["operating_evidence_id"].duplicated().any():

        raise ValueError(
            "Duplicate operating evidence samples"
        )

    if population["operating_evidence_id"].duplicated().any():

        raise ValueError(
            "Duplicate population evidence IDs"
        )

    if not samples["operating_evidence_id"].isin(
        population["operating_evidence_id"]
    ).all():

        raise ValueError(
            "Sample contains unknown population records"
        )

    if not samples["control_id"].isin(
        plan["control_id"]
    ).all():

        raise ValueError(
            "Sample contains unplanned controls"
        )

    samples["attribute_fail_count"] = (
        samples[OPERATING_CRITERIA] == "Fail"
    ).sum(axis=1)

    samples["attribute_unknown_count"] = (
        samples[OPERATING_CRITERIA] == "Unknown"
    ).sum(axis=1)

    sample_conclusions = []
    sample_findings = []

    for _, row in samples.iterrows():

        findings = []

        for number in range(1, 4):

            criterion = row[f"criterion_{number}"]
            result = row[f"result_{number}"]

            if result != "Pass":

                findings.append(
                    f"{criterion}: {result}"
                )

        if row["attribute_fail_count"] > 0:

            conclusion = "Fail"

        elif row["attribute_unknown_count"] > 0:

            conclusion = "Insufficient Evidence"

        else:

            conclusion = "Pass"

        sample_conclusions.append(conclusion)

        sample_findings.append(
            "; ".join(findings)
            if findings
            else "None"
        )

    samples["sample_conclusion"] = (
        sample_conclusions
    )

    samples["sample_findings"] = (
        sample_findings
    )

    operating_results = []

    for _, test in plan.iterrows():

        control_id = test["control_id"]

        selected = samples[
            samples["control_id"] == control_id
        ]

        population_count = int(
            (
                population["control_id"]
                == control_id
            ).sum()
        )

        planned = int(
            test["planned_sample_size"]
        )

        tested = len(selected)

        if population_count != int(
            test["population_size"]
        ):

            raise ValueError(
                f"Population mismatch for {control_id}"
            )

        if not 0 < planned <= population_count:

            raise ValueError(
                f"Invalid sampling plan for {control_id}"
            )

        if tested > planned:

            raise ValueError(
                f"Excess samples for {control_id}"
            )

        passed = int(
            (
                selected["sample_conclusion"]
                == "Pass"
            ).sum()
        )

        failed = int(
            (
                selected["sample_conclusion"]
                == "Fail"
            ).sum()
        )

        unknown = int(
            (
                selected["sample_conclusion"]
                == "Insufficient Evidence"
            ).sum()
        )

        untested = planned - tested

        maximum_rate = float(
            test["max_exception_rate"]
        )

        if not 0 <= maximum_rate <= 1:

            raise ValueError(
                f"Invalid exception threshold for {control_id}"
            )

        observed_rate = (
            failed / tested
            if tested
            else None
        )

        maximum_potential_rate = (
            failed + unknown + untested
        ) / planned

        if (
            observed_rate is not None
            and observed_rate > maximum_rate
        ):

            conclusion = "Ineffective"

        elif unknown > 0 or untested > 0:

            conclusion = "Inconclusive"

        else:

            conclusion = "Effective"

        operating_results.append({

            "test_id": test["test_id"],

            "control_id": control_id,

            "population_size": population_count,

            "planned_sample_size": planned,

            "samples_tested": tested,

            "passed_samples": passed,

            "failed_samples": failed,

            "unknown_samples": unknown,

            "untested_samples": untested,

            "sampling_coverage_pct": (
                tested / population_count * 100
            ),

            "observed_exception_rate": observed_rate,

            "potential_exception_rate": (
                maximum_potential_rate
            ),

            "max_exception_rate": maximum_rate,

            "critical_control": test[
                "critical_control"
            ],

            "operating_conclusion": conclusion

        })

    return (
        pd.DataFrame(operating_results),
        samples
    )


def overall_conclusion(design, operating):

    design_failed = (
        design == "Design Deficiency"
    )

    operating_failed = (
        operating == "Ineffective"
    )

    if design_failed and operating_failed:

        return "Design & Operating Deficiency"

    if design_failed:

        return "Design Deficiency"

    if operating_failed:

        return "Operating Deficiency"

    if (
        design == "Effective Design"
        and operating == "Effective"
    ):

        return "Effective"

    return "Insufficient Assurance"


def assess_controls():

    controls = pd.read_csv(
        DATA_DIR / "controls.csv"
    )

    design = assess_design()

    operating, samples = assess_operating()

    if controls["control_id"].duplicated().any():

        raise ValueError(
            "Duplicate control inventory IDs"
        )

    control_ids = set(controls["control_id"])

    if set(design["control_id"]) != control_ids:

        raise ValueError(
            "Design assessment scope mismatch"
        )

    if set(operating["control_id"]) != control_ids:

        raise ValueError(
            "Operating assessment scope mismatch"
        )

    assessment = controls.merge(

        design,

        on="control_id",

        how="left",

        validate="one_to_one"

    ).merge(

        operating,

        on="control_id",

        how="left",

        validate="one_to_one"
    )

    conclusions = []

    for _, row in assessment.iterrows():

        conclusion = overall_conclusion(

            row["design_conclusion"],

            row["operating_conclusion"]
        )

        conclusions.append(conclusion)

    assessment["overall_conclusion"] = (
        conclusions
    )

    return assessment, samples


def assessment_summary(assessment, samples):

    return {

        "controls_assessed": len(assessment),

        "population_records": int(
            assessment["population_size"].sum()
        ),

        "planned_samples": int(
            assessment["planned_sample_size"].sum()
        ),

        "samples_tested": len(samples),

        "design_attributes_assessed": (
            len(assessment) * len(DESIGN_CRITERIA)
        ),

        "operating_attributes_assessed": (
            len(samples) * len(OPERATING_CRITERIA)
        ),

        "effective_designs": int(
            (
                assessment["design_conclusion"]
                == "Effective Design"
            ).sum()
        ),

        "design_deficiencies": int(
            (
                assessment["design_conclusion"]
                == "Design Deficiency"
            ).sum()
        ),

        "design_evidence_gaps": int(
            (
                assessment["design_conclusion"]
                == "Insufficient Evidence"
            ).sum()
        ),

        "operating_effective": int(
            (
                assessment["operating_conclusion"]
                == "Effective"
            ).sum()
        ),

        "operating_ineffective": int(
            (
                assessment["operating_conclusion"]
                == "Ineffective"
            ).sum()
        ),

        "operating_inconclusive": int(
            (
                assessment["operating_conclusion"]
                == "Inconclusive"
            ).sum()
        ),

        "passed_samples": int(
            assessment["passed_samples"].sum()
        ),

        "failed_samples": int(
            assessment["failed_samples"].sum()
        ),

        "unknown_samples": int(
            assessment["unknown_samples"].sum()
        ),

        "fully_effective_controls": int(
            (
                assessment["overall_conclusion"]
                == "Effective"
            ).sum()
        ),

        "critical_controls_not_effective": int(

            (
                (
                    assessment["critical_control"]
                    == "Yes"
                )

                &

                (
                    assessment["overall_conclusion"]
                    != "Effective"
                )
            ).sum()
        )
    }


if __name__ == "__main__":

    assessment, samples = assess_controls()

    summary = assessment_summary(
        assessment,
        samples
    )

    print("\nGRIDBRIDGE - CONTROL ASSURANCE ASSESSMENT")
    print("=" * 65)

    for key, value in summary.items():

        label = key.replace("_", " ").title()

        print(f"{label}: {value:,}")

    print("\nDESIGN EFFECTIVENESS")
    print("=" * 65)

    print(
        assessment["design_conclusion"]
        .value_counts()
        .to_string()
    )

    print("\nOPERATING EFFECTIVENESS")
    print("=" * 65)

    print(
        assessment["operating_conclusion"]
        .value_counts()
        .to_string()
    )

    print("\nOVERALL CONTROL CONCLUSIONS")
    print("=" * 65)

    print(
        assessment["overall_conclusion"]
        .value_counts()
        .to_string()
    )

    print("\nCONTROL ASSESSMENT REGISTER")
    print("=" * 65)

    columns = [

        "control_id",

        "design_conclusion",

        "samples_tested",

        "failed_samples",

        "unknown_samples",

        "observed_exception_rate",

        "operating_conclusion",

        "overall_conclusion"
    ]

    print(
        assessment[columns]
        .round(4)
        .to_string(index=False)
    )

    OUTPUT_DIR.mkdir(exist_ok=True)

    assessment.to_csv(

        OUTPUT_DIR / "control_assessment.csv",

        index=False
    )

    samples.to_csv(

        OUTPUT_DIR / "operating_sample_results.csv",

        index=False
    )

    pd.DataFrame([summary]).to_csv(

        OUTPUT_DIR / "control_assessment_summary.csv",

        index=False
    )

    print("\nGenerated assessment reports:")

    print(
        OUTPUT_DIR / "control_assessment.csv"
    )

    print(
        OUTPUT_DIR / "operating_sample_results.csv"
    )

    print(
        OUTPUT_DIR / "control_assessment_summary.csv"
    )

    print("\nAll assessment results are synthetic.")
