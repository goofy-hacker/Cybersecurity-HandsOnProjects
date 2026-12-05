"""
GridBridge 2.0 - Audit Findings Register

Converts synthetic control assessment results into
risk-informed audit findings and remediation priorities.

This is a fictional GRC assessment engagement.
"""

from pathlib import Path
import pandas as pd

from gridbridge.control_assessment import assess_controls
from gridbridge.governance import assess_risk_governance


BASE = Path(__file__).resolve().parents[1]
DATA_DIR = BASE / "data"
OUTPUT_DIR = BASE / "outputs"

ASSESSMENT_DATE = pd.Timestamp("2026-12-02")

REMEDIATION_TARGETS = {
    "Critical": 15,
    "High": 30,
    "Medium": 60,
    "Low": 90
}

SEVERITY_ORDER = {
    "Critical": 1,
    "High": 2,
    "Medium": 3,
    "Low": 4
}


def get_related_risks(control_id, risks):

    mask = risks["control_ids"].fillna("").apply(
        lambda value: control_id in [
            item.strip()
            for item in str(value).split(";")
        ]
    )

    return risks.loc[mask].copy()


def determine_severity(control, related_risks):

    critical_control = (
        control["critical_control"] == "Yes"
    )

    confirmed_deficiency = (
        control["design_conclusion"] == "Design Deficiency"
        or control["operating_conclusion"] == "Ineffective"
    )

    critical_risk = (
        related_risks["governance_classification"]
        == "Critical Exposure"
    ).any()

    if confirmed_deficiency:

        if critical_control and critical_risk:
            return "Critical"

        if critical_control or critical_risk:
            return "High"

        return "Medium"

    if critical_control or critical_risk:
        return "Medium"

    return "Low"


def generate_findings(as_of=ASSESSMENT_DATE):

    as_of = pd.Timestamp(as_of)

    controls, samples = assess_controls()

    risks = assess_risk_governance()

    findings = []

    for _, control in controls.iterrows():

        if control["overall_conclusion"] == "Effective":
            continue

        control_id = control["control_id"]

        related = get_related_risks(
            control_id,
            risks
        )

        severity = determine_severity(
            control,
            related
        )

        target_days = REMEDIATION_TARGETS[severity]

        due_date = (
            as_of + pd.Timedelta(days=target_days)
        )

        design_failed = (
            control["design_conclusion"]
            == "Design Deficiency"
        )

        operating_failed = (
            control["operating_conclusion"]
            == "Ineffective"
        )

        confirmed = design_failed or operating_failed

        condition = []

        recommendations = []

        if design_failed:

            condition.append(
                f"Design deficiency: "
                f"{control['design_observation']}"
            )

            recommendations.append(
                control["recommended_action"]
            )

        elif (
            control["design_conclusion"]
            == "Insufficient Evidence"
        ):

            condition.append(
                f"Design assurance gap: "
                f"{control['design_observation']}"
            )

            recommendations.append(
                control["recommended_action"]
            )

        if operating_failed:

            condition.append(
                f"{control['failed_samples']} of "
                f"{control['samples_tested']} samples "
                f"failed operating effectiveness testing. "
                f"Observed exception rate: "
                f"{control['observed_exception_rate']:.1%}; "
                f"permitted threshold: "
                f"{control['max_exception_rate']:.1%}."
            )

            recommendations.append(
                "Investigate operational exceptions, "
                "perform root cause analysis and "
                "implement corrective controls."
            )

        if control["unknown_samples"] > 0:

            condition.append(
                f"{control['unknown_samples']} sampled "
                "records lacked sufficient evidence."
            )

            recommendations.append(
                "Obtain missing evidence and "
                "repeat affected testing procedures."
            )

        if control["untested_samples"] > 0:

            condition.append(
                f"{control['untested_samples']} planned "
                "samples were not tested."
            )

            recommendations.append(
                "Complete outstanding sample testing."
            )

        exceptions = samples[
            (samples["control_id"] == control_id)
            & (samples["sample_conclusion"] != "Pass")
        ]

        evidence_refs = exceptions[
            "operating_evidence_id"
        ].astype(str).tolist()

        evidence_refs.insert(
            0,
            str(control["evidence_id"])
        )

        risk_ids = related[
            "risk_id"
        ].astype(str).tolist()

        business_impacts = related[
            "business_impact"
        ].dropna().astype(str).unique().tolist()

        risk_exposure = float(
            related["residual_eal_usd"].sum()
        )

        if confirmed:
            finding_type = "Confirmed Deficiency"
        else:
            finding_type = "Assurance Gap"

        findings.append({

            "finding_id": (
                f"AF-{control_id.split('-')[-1]}"
            ),

            "control_id": control_id,

            "control_name": control["control_name"],

            "domain": control["domain"],

            "finding_type": finding_type,

            "severity": severity,

            "finding_title": (
                f"{control['control_name']} - "
                f"{control['overall_conclusion']}"
            ),

            "assessment_criteria": (
                f"All design requirements satisfied; "
                f"operating exception rate at or below "
                f"{control['max_exception_rate']:.1%}; "
                "sufficient evidence available."
            ),

            "condition": " ".join(condition),

            "root_cause_status": (
                "Pending management investigation"
            ),

            "design_conclusion": (
                control["design_conclusion"]
            ),

            "operating_conclusion": (
                control["operating_conclusion"]
            ),

            "samples_tested": int(
                control["samples_tested"]
            ),

            "failed_samples": int(
                control["failed_samples"]
            ),

            "unknown_samples": int(
                control["unknown_samples"]
            ),

            "observed_exception_rate": (
                control["observed_exception_rate"]
            ),

            "related_risk_ids": ";".join(risk_ids),

            "business_impact": (
                "; ".join(business_impacts)
                if business_impacts
                else "No mapped business risk"
            ),

            "linked_residual_eal_usd": (
                risk_exposure
            ),

            "framework_reference": (
                control["indicative_csf_2_outcome"]
            ),

            "evidence_references": (
                ";".join(evidence_refs)
            ),

            "design_workpaper": (
                control["workpaper_id"]
            ),

            "recommendation": " ".join(
                dict.fromkeys(recommendations)
            ),

            "remediation_owner": control["owner"],

            "identified_date": as_of.date(),

            "target_remediation_date": due_date.date(),

            "target_days": target_days,

            "management_response": "Pending",

            "finding_status": "Open",

            "validation_requirement": (
                "Obtain corrective action evidence and "
                "perform independent retesting before closure."
            ),

            "evidence_origin": "Synthetic simulation"
        })

    if not findings:
        return pd.DataFrame(
            columns=[
                "finding_id",
                "control_id",
                "finding_type",
                "severity",
                "finding_status",
                "remediation_owner",
                "linked_residual_eal_usd"
            ]
        )

    register = pd.DataFrame(findings)

    register["severity_rank"] = (
        register["severity"].map(SEVERITY_ORDER)
    )

    register = register.sort_values(
        [
            "severity_rank",
            "linked_residual_eal_usd"
        ],
        ascending=[True, False]
    )

    return register.reset_index(drop=True)


def findings_summary(findings):

    counts = findings["severity"].value_counts()

    return {

        "total_findings": len(findings),

        "critical_findings": int(
            counts.get("Critical", 0)
        ),

        "high_findings": int(
            counts.get("High", 0)
        ),

        "medium_findings": int(
            counts.get("Medium", 0)
        ),

        "low_findings": int(
            counts.get("Low", 0)
        ),

        "confirmed_deficiencies": int(
            (
                findings["finding_type"]
                == "Confirmed Deficiency"
            ).sum()
        ),

        "assurance_gaps": int(
            (
                findings["finding_type"]
                == "Assurance Gap"
            ).sum()
        ),

        "open_findings": int(
            (
                findings["finding_status"]
                == "Open"
            ).sum()
        ),

        "accountable_owners": int(
            findings["remediation_owner"].nunique()
        )
    }


if __name__ == "__main__":

    findings = generate_findings()

    summary = findings_summary(findings)

    print("\nGRIDBRIDGE - AUDIT FINDINGS REGISTER")
    print("=" * 65)

    for key, value in summary.items():

        print(
            f"{key.replace('_', ' ').title()}: {value}"
        )

    print("\nPRIORITIZED AUDIT FINDINGS")
    print("=" * 65)

    if not findings.empty:

        columns = [
            "finding_id",
            "control_id",
            "severity",
            "finding_type",
            "remediation_owner",
            "target_remediation_date"
        ]

        print(
            findings[columns].to_string(index=False)
        )

    OUTPUT_DIR.mkdir(exist_ok=True)

    findings.to_csv(
        OUTPUT_DIR / "audit_findings_register.csv",
        index=False
    )

    pd.DataFrame([summary]).to_csv(
        OUTPUT_DIR / "audit_findings_summary.csv",
        index=False
    )

    print("\nGenerated reports:")

    print(
        OUTPUT_DIR / "audit_findings_register.csv"
    )

    print(
        OUTPUT_DIR / "audit_findings_summary.csv"
    )

    print(
        "\nLinked risk exposure is provided for context."
        "\nDo not sum exposure across findings because "
        "multiple controls may address the same risk."
    )

    print("\nAll findings are synthetic.")
