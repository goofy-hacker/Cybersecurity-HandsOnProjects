from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def load_governance_policy():
    policy = pd.read_csv(DATA_DIR / "governance_policy.csv")

    policy["maximum_ratio_inclusive"] = (
        policy["maximum_ratio_inclusive"].fillna(float("inf"))
    )

    return policy


def classify_risk(ratio, policy):
    if pd.isna(ratio) or ratio < 0:
        raise ValueError("Invalid risk appetite ratio")

    for _, rule in policy.iterrows():
        lower = rule["minimum_ratio_exclusive"]
        upper = rule["maximum_ratio_inclusive"]

        if lower < ratio <= upper:
            return {
                "governance_classification": rule["classification"],
                "approval_authority": rule["approval_authority"],
                "required_action": rule["required_action"],
                "review_frequency_days": int(
                    rule["review_frequency_days"]
                ),
                "max_exception_days": int(
                    rule["max_exception_days"]
                ),
            }

    raise ValueError(f"No governance rule for ratio: {ratio}")


def assess_risk_governance(risks=None):
    if risks is None:
        risks = pd.read_csv(DATA_DIR / "risks.csv")

    risks = risks.copy()
    policy = load_governance_policy()

    if (risks["appetite_eal_usd"] <= 0).any():
        raise ValueError("Risk appetite must be greater than zero")

    # Calculate financial exposure using the existing methodology.
    risks["inherent_eal_usd"] = (
        risks["annual_frequency"]
        * risks["mean_severity_usd"]
    )

    risks["residual_eal_usd"] = (
        risks["inherent_eal_usd"]
        * (
            1 - risks["preventive_effectiveness"]
            * risks["evidence_confidence"]
        )
        * (
            1 - risks["responsive_effectiveness"]
            * risks["evidence_confidence"]
        )
    )

    # Calculate appetite and tolerance indicators.
    risks["appetite_ratio"] = (
        risks["residual_eal_usd"]
        / risks["appetite_eal_usd"]
    )

    risks["appetite_utilization_pct"] = (
        risks["appetite_ratio"] * 100
    )

    risks["tolerance_limit_usd"] = (
        risks["appetite_eal_usd"] * 1.25
    )

    risks["appetite_excess_usd"] = (
        risks["residual_eal_usd"]
        - risks["appetite_eal_usd"]
    ).clip(lower=0)

    risks["tolerance_excess_usd"] = (
        risks["residual_eal_usd"]
        - risks["tolerance_limit_usd"]
    ).clip(lower=0)

    # Assign management authority and required actions.
    decisions = pd.DataFrame(
        [
            classify_risk(ratio, policy)
            for ratio in risks["appetite_ratio"]
        ],
        index=risks.index,
    )

    for column in decisions.columns:
        risks[column] = decisions[column]

    risks["escalation_required"] = (
        risks["appetite_ratio"] > 1.25
    )

    return risks


def governance_summary(risks):
    counts = risks["governance_classification"].value_counts()

    return {
        "total_risks": len(risks),
        "within_appetite": int(
            counts.get("Within Appetite", 0)
        ),
        "above_appetite": int(
            counts.get("Above Appetite", 0)
        ),
        "outside_tolerance": int(
            counts.get("Outside Tolerance", 0)
        ),
        "critical_exposure": int(
            counts.get("Critical Exposure", 0)
        ),
        "escalation_required": int(
            risks["escalation_required"].sum()
        ),
        "total_appetite_excess_usd": float(
            risks["appetite_excess_usd"].sum()
        ),
        "total_tolerance_excess_usd": float(
            risks["tolerance_excess_usd"].sum()
        ),
    }


if __name__ == "__main__":
    assessment = assess_risk_governance()
    summary = governance_summary(assessment)

    print("\nGRIDBRIDGE - RISK GOVERNANCE ASSESSMENT")
    print("=" * 55)

    for key, value in summary.items():
        label = key.replace("_", " ").title()

        if key.endswith("_usd"):
            print(f"{label}: ${value:,.2f}")
        else:
            print(f"{label}: {value}")

    print("\nRISK GOVERNANCE CLASSIFICATIONS")
    print("=" * 55)

    columns = [
        "risk_id",
        "residual_eal_usd",
        "appetite_utilization_pct",
        "governance_classification",
        "approval_authority",
    ]

    print(
        assessment[columns]
        .round(2)
        .to_string(index=False)
    )

    output_dir = DATA_DIR.parent / "outputs"
    output_dir.mkdir(exist_ok=True)

    output_file = output_dir / "governance_assessment.csv"
    assessment.to_csv(output_file, index=False)

    print(f"\nAssessment exported to: {output_file}")
