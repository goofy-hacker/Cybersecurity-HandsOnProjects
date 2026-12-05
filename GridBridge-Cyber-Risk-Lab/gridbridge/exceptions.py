"""
GridBridge 2.0 - Risk Acceptance and Exception Validation

Validates synthetic management decisions against
the enterprise risk governance policy.
"""

from datetime import date
import pandas as pd

from gridbridge.governance import (
    DATA_DIR,
    assess_risk_governance,
)


def assess_exceptions(as_of=None, risks=None):

    # Fixed assessment date for reproducible portfolio results.
    as_of = pd.Timestamp(as_of or date(2026, 12, 2)).normalize()

    governance = assess_risk_governance(risks)

    exceptions = pd.read_csv(
        DATA_DIR / "risk_acceptance.csv"
    )

    date_columns = [
        "request_date",
        "approval_date",
        "expiration_date",
        "next_review_date",
    ]

    for column in date_columns:
        exceptions[column] = pd.to_datetime(
            exceptions[column], errors="coerce"
        )

    governance_fields = [
        "risk_id",
        "residual_eal_usd",
        "appetite_ratio",
        "governance_classification",
        "approval_authority",
        "max_exception_days",
        "review_frequency_days",
    ]

    assessment = exceptions.merge(
        governance[governance_fields],
        on="risk_id",
        how="left",
        suffixes=("_recorded", "_required"),
    )

    results = []

    for _, row in assessment.iterrows():

        findings = []
        status = row["status"]
        decision = row["decision"]

        temporary = (
            decision == "Defer"
            or (
                decision == "Accept"
                and row["appetite_ratio"] > 1
            )
        )

        if pd.isna(row["governance_classification"]):
            findings.append("Unknown risk reference")
            result = "Invalid Record"

        elif status == "Pending":
            result = "Awaiting Decision"

        elif status == "Rejected":
            result = "Rejected"

        elif status == "Approved":

            if (
                row["approval_authority_recorded"]
                != row["approval_authority_required"]
            ):
                findings.append("Incorrect approval authority")

            if pd.isna(row["approval_date"]):
                findings.append("Missing approval date")

            elif row["approval_date"] > as_of:
                findings.append("Future approval date")

            if (
                pd.notna(row["request_date"])
                and pd.notna(row["approval_date"])
                and row["approval_date"] < row["request_date"]
            ):
                findings.append("Approval precedes request")

            if (
                pd.isna(row["business_justification"])
                or not str(row["business_justification"]).strip()
            ):
                findings.append("Missing business justification")

            if (
                pd.isna(row["compensating_controls"])
                or not str(row["compensating_controls"]).strip()
            ):
                findings.append("Missing compensating controls")

            if temporary:

                if pd.isna(row["expiration_date"]):
                    findings.append("Missing expiration date")

                elif pd.notna(row["approval_date"]):

                    duration = (
                        row["expiration_date"]
                        - row["approval_date"]
                    ).days

                    if duration <= 0:
                        findings.append("Invalid exception duration")

                    if duration > row["max_exception_days"]:
                        findings.append(
                            "Exceeds permitted exception duration"
                        )

            if (
                pd.notna(row["expiration_date"])
                and row["expiration_date"] < as_of
            ):
                findings.append("Exception expired")

            if pd.isna(row["next_review_date"]):
                findings.append("Missing review date")

            else:

                if row["next_review_date"] < as_of:
                    findings.append("Risk review overdue")

                if pd.notna(row["approval_date"]):

                    review_interval = (
                        row["next_review_date"]
                        - row["approval_date"]
                    ).days

                    if review_interval < 0:
                        findings.append("Invalid review date")

                    if review_interval > row["review_frequency_days"]:
                        findings.append(
                            "Review interval exceeds policy"
                        )

            if "Exception expired" in findings:
                result = "Expired"

            elif findings:
                result = "Policy Violation"

            elif temporary:
                result = "Active Exception"

            else:
                result = "Valid Approval"

        else:
            findings.append("Unrecognized approval status")
            result = "Invalid Record"

        results.append({
            "validation_status": result,
            "policy_findings": (
                "; ".join(findings)
                if findings
                else "None"
            ),
            "finding_count": len(findings),
            "assessment_date": as_of.date(),
        })

    validation = pd.DataFrame(
        results, index=assessment.index
    )

    return pd.concat(
        [assessment, validation], axis=1
    )


if __name__ == "__main__":

    assessment = assess_exceptions()

    print("\nGRIDBRIDGE - RISK EXCEPTION VALIDATION")
    print("=" * 65)

    print("\nEXCEPTION STATUS SUMMARY")

    print(
        assessment["validation_status"].value_counts()
        .to_string()
    )

    print("\nDETAILED POLICY FINDINGS")

    columns = [
        "exception_id",
        "risk_id",
        "decision",
        "validation_status",
        "policy_findings",
    ]

    print(
        assessment[columns].to_string(index=False)
    )

    print(
        "\nTotal policy findings:",
        assessment["finding_count"].sum()
    )

    output_dir = DATA_DIR.parent / "outputs"
    output_dir.mkdir(exist_ok=True)

    output_file = output_dir / "exception_assessment.csv"

    assessment.to_csv(output_file, index=False)

    print(f"\nAssessment exported to: {output_file}")
