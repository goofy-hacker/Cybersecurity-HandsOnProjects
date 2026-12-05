"""
GridBridge 2.0
Synthetic Operating Effectiveness Evidence Generator

Generates fictional operational evidence populations
and reproducible audit samples for 21 security controls.

No real organizational information is used.
"""

from pathlib import Path
from datetime import date, timedelta
import random
import pandas as pd


BASE = Path(__file__).resolve().parents[1]
DATA_DIR = BASE / "data"

SEED = 42

PERIOD_START = date(2026, 1, 1)
PERIOD_END = date(2026, 11, 30)


# Control-specific operational testing attributes.

CONTROL_CRITERIA = {

    "CTRL-01": [
        "Privileged MFA enabled",
        "Approved authentication method",
        "MFA enforcement verified"
    ],

    "CTRL-02": [
        "Device compliance verified",
        "Conditional access enforced",
        "Exceptions appropriately authorized"
    ],

    "CTRL-03": [
        "Backup completed successfully",
        "Restoration verified",
        "Recovery objectives satisfied"
    ],

    "CTRL-04": [
        "Recovery exercise completed",
        "Recovery objectives achieved",
        "Exercise results reviewed"
    ],

    "CTRL-05": [
        "Payload signature verified",
        "Schema validation completed",
        "Data provenance verified"
    ],

    "CTRL-06": [
        "Anomaly detected",
        "Alert generated",
        "Event appropriately escalated"
    ],

    "CTRL-07": [
        "Secret scanning completed",
        "Exposed credentials remediated",
        "Token rotation verified"
    ],

    "CTRL-08": [
        "Permissions appropriately scoped",
        "Service identity reviewed",
        "Excess privileges remediated"
    ],

    "CTRL-09": [
        "Vendor assessment completed",
        "Assurance evidence current",
        "Vendor risk decision documented"
    ],

    "CTRL-10": [
        "Security clauses documented",
        "Recovery obligations defined",
        "Incident notification terms defined"
    ],

    "CTRL-11": [
        "Access review completed",
        "Reviewer approval recorded",
        "Access exceptions remediated"
    ],

    "CTRL-12": [
        "Public access restricted",
        "Storage guardrails enforced",
        "Configuration exceptions reviewed"
    ],

    "CTRL-13": [
        "Data classification assigned",
        "Handling requirements followed",
        "Lifecycle requirements applied"
    ],

    "CTRL-14": [
        "Rate limiting configured",
        "Bot protection enabled",
        "Protection thresholds validated"
    ],

    "CTRL-15": [
        "Service objectives monitored",
        "Rollback criteria evaluated",
        "Corrective action documented"
    ],

    "CTRL-16": [
        "Required logs collected",
        "Retention requirements satisfied",
        "Logging coverage verified"
    ],

    "CTRL-17": [
        "Alert investigated",
        "Severity appropriately assigned",
        "Escalation completed on time"
    ],

    "CTRL-18": [
        "Retention schedule applied",
        "Deletion completed",
        "Deletion outcome verified"
    ],

    "CTRL-19": [
        "Endpoint enrolled in EDR",
        "Protection status healthy",
        "Isolation capability verified"
    ],

    "CTRL-20": [
        "Training data lineage verified",
        "Model drift evaluated",
        "Model release appropriately approved"
    ],

    "CTRL-21": [
        "Production change authorized",
        "Peer review completed",
        "Rollback procedure documented"
    ]
}


# Synthetic scenario assumptions.
#
# Each tuple contains:
# probability of an operational failure,
# probability of incomplete evidence.
#
# These are authored simulation assumptions,
# not measured organizational failure rates.

CONTROL_PROFILES = {

    "CTRL-01": (0.03, 0.02),
    "CTRL-02": (0.12, 0.05),
    "CTRL-03": (0.15, 0.25),
    "CTRL-04": (0.00, 0.00),
    "CTRL-05": (0.22, 0.08),
    "CTRL-06": (0.18, 0.25),
    "CTRL-07": (0.02, 0.01),
    "CTRL-08": (0.20, 0.06),
    "CTRL-09": (0.18, 0.30),
    "CTRL-10": (0.02, 0.01),
    "CTRL-11": (0.16, 0.05),
    "CTRL-12": (0.14, 0.25),
    "CTRL-13": (0.03, 0.02),
    "CTRL-14": (0.12, 0.06),
    "CTRL-15": (0.16, 0.25),
    "CTRL-16": (0.06, 0.03),
    "CTRL-17": (0.13, 0.05),
    "CTRL-18": (0.20, 0.30),
    "CTRL-19": (0.03, 0.01),
    "CTRL-20": (0.25, 0.10),
    "CTRL-21": (0.15, 0.25)
}


def random_event_date(rng):

    total_days = (PERIOD_END - PERIOD_START).days

    return PERIOD_START + timedelta(
        days=rng.randint(0, total_days)
    )


def generate_evidence():

    rng = random.Random(SEED)

    plan = pd.read_csv(
        DATA_DIR / "control_test_plan.csv"
    )

    controls = pd.read_csv(
        DATA_DIR / "controls.csv"
    )

    population_records = []
    sample_records = []

    for _, test in plan.iterrows():

        control_id = test["control_id"]

        control = controls.loc[
            controls["control_id"] == control_id
        ].iloc[0]

        criteria = CONTROL_CRITERIA[control_id]

        failure_probability, missing_probability = (
            CONTROL_PROFILES[control_id]
        )

        population_size = int(
            test["population_size"]
        )

        sample_size = int(
            test["planned_sample_size"]
        )

        if not 0 < sample_size <= population_size:

            raise ValueError(
                f"Invalid sample size for {control_id}"
            )

        selected_records = set(
            rng.sample(
                range(1, population_size + 1),
                sample_size
            )
        )

        for number in range(
            1, population_size + 1
        ):

            outcomes = ["Pass", "Pass", "Pass"]

            # Introduce observable operational deficiencies.

            if rng.random() < failure_probability:

                failed_attribute = rng.randrange(3)

                outcomes[failed_attribute] = "Fail"

            # Introduce incomplete supporting evidence.

            if rng.random() < missing_probability:

                unknown_attribute = rng.randrange(3)

                if outcomes[unknown_attribute] != "Fail":

                    outcomes[unknown_attribute] = "Unknown"

            evidence_id = (
                f"OE-{control_id.replace('CTRL-', '')}"
                f"-{number:04d}"
            )

            observations = []

            for criterion, result in zip(
                criteria, outcomes
            ):

                if result == "Fail":

                    observations.append(
                        f"{criterion}: requirement not satisfied"
                    )

                elif result == "Unknown":

                    observations.append(
                        f"{criterion}: supporting evidence unavailable"
                    )

            if not observations:

                observations.append(
                    "All specified attributes satisfied "
                    "in the synthetic record"
                )

            record = {

                "operating_evidence_id": evidence_id,

                "test_id": test["test_id"],

                "control_id": control_id,

                "control_name": control["control_name"],

                "control_owner": control["owner"],

                "record_date": random_event_date(rng).isoformat(),

                "criterion_1": criteria[0],
                "result_1": outcomes[0],

                "criterion_2": criteria[1],
                "result_2": outcomes[1],

                "criterion_3": criteria[2],
                "result_3": outcomes[2],

                "source_type": test["required_evidence"],

                "observation": "; ".join(observations),

                "selected_for_testing": (
                    "Yes"
                    if number in selected_records
                    else "No"
                ),

                "evidence_origin": "Synthetic simulation"
            }

            population_records.append(record)

            if number in selected_records:

                sample_records.append(record.copy())

    population = pd.DataFrame(
        population_records
    )

    samples = pd.DataFrame(
        sample_records
    )

    return population, samples


if __name__ == "__main__":

    population, samples = generate_evidence()

    population.to_csv(
        DATA_DIR / "operating_evidence_population.csv",
        index=False
    )

    samples.to_csv(
        DATA_DIR / "operating_test_samples.csv",
        index=False
    )

    print("\nGRIDBRIDGE - OPERATING EVIDENCE")
    print("=" * 55)

    print(
        "Controls covered:",
        population["control_id"].nunique()
    )

    print(
        "Population records:",
        len(population)
    )

    print(
        "Selected audit samples:",
        len(samples)
    )

    print(
        "Sampling coverage:",
        f"{len(samples) / len(population):.2%}"
    )

    print(
        "Sample attributes available for assessment:",
        len(samples) * 3
    )

    print("\nSAMPLING DISTRIBUTION")
    print("=" * 55)

    summary = population.groupby(
        "control_id"
    ).size().rename("Population")

    sampled = samples.groupby(
        "control_id"
    ).size().rename("Selected Samples")

    print(
        pd.concat(
            [summary, sampled],
            axis=1
        ).to_string()
    )

    print("\nGenerated files:")

    print(
        DATA_DIR / "operating_evidence_population.csv"
    )

    print(
        DATA_DIR / "operating_test_samples.csv"
    )

    print("\nAll records are synthetic.")
