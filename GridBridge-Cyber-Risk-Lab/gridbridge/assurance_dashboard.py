"""
GridBridge 2.0 - Control Assurance Dashboard

Interactive synthetic control assessment,
audit findings and workpaper review.
"""

import pandas as pd
import plotly.express as px
import streamlit as st

from gridbridge.control_assessment import (
    assess_controls,
    assessment_summary,
)

from gridbridge.audit_findings import (
    generate_findings,
    findings_summary,
)

from gridbridge.engine import validate_mappings


COLORS = {
    "Effective": "#22c55e",
    "Effective Design": "#22c55e",
    "Design Deficiency": "#f97316",
    "Operating Deficiency": "#ef4444",
    "Design & Operating Deficiency": "#dc2626",
    "Insufficient Evidence": "#eab308",
    "Insufficient Assurance": "#eab308",
    "Ineffective": "#ef4444",
    "Inconclusive": "#eab308",
    "Critical": "#dc2626",
    "High": "#f97316",
    "Medium": "#eab308",
    "Low": "#22c55e",
    "Pass": "#22c55e",
    "Fail": "#ef4444"
}


def distribution_chart(data, column, title):

    distribution = (
        data[column]
        .value_counts()
        .rename_axis("Conclusion")
        .reset_index(name="Count")
    )

    fig = px.bar(
        distribution,
        x="Conclusion",
        y="Count",
        color="Conclusion",
        color_discrete_map=COLORS,
        text="Count",
        title=title
    )

    fig.update_layout(
        showlegend=False,
        height=370,
        xaxis_title=None,
        yaxis_title="Controls"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


def download_csv(data, label, filename):

    st.download_button(
        label,
        data.to_csv(index=False).encode("utf-8"),
        filename,
        "text/csv",
        use_container_width=True
    )


def render_assurance_dashboard(raw, controls, evidence):

    st.markdown(
        '<div class="hero">Security Assurance & IT Audit</div>',
        unsafe_allow_html=True
    )

    st.title("Control Assurance Center")

    st.caption(
        "Evaluate control design, operating effectiveness, "
        "audit exceptions and remediation priorities."
    )

    try:

        assessment, samples = assess_controls()

        summary = assessment_summary(
            assessment,
            samples
        )

        findings = generate_findings()

        finding_metrics = findings_summary(findings)

    except Exception as exc:

        st.error(
            f"Control assessment could not be completed: {exc}"
        )

        return

    st.info(
        "This assurance engagement uses fixed synthetic "
        "control workpapers and operating evidence. "
        "Audit findings use the baseline risk register, "
        "not edited or imported session risk assumptions."
    )

    a, b, c, d = st.columns(4)

    a.metric(
        "Controls assessed",
        summary["controls_assessed"]
    )

    b.metric(
        "Operating samples tested",
        summary["samples_tested"]
    )

    c.metric(
        "Fully effective controls",
        summary["fully_effective_controls"]
    )

    d.metric(
        "Audit findings",
        finding_metrics["total_findings"]
    )

    st.divider()

    tabs = st.tabs([

        "Assurance Overview",

        "Design Effectiveness",

        "Operating Effectiveness",

        "Audit Findings",

        "Audit Workpapers",

        "Control & Evidence Mapping"
    ])


    # ========================================================
    # TAB 1 - ASSURANCE OVERVIEW
    # ========================================================

    with tabs[0]:

        st.subheader("Executive assurance overview")

        a, b, c = st.columns(3)

        a.metric(
            "Population records",
            f"{summary['population_records']:,}"
        )

        b.metric(
            "Design attributes assessed",
            summary["design_attributes_assessed"]
        )

        c.metric(
            "Operating attributes assessed",
            f"{summary['operating_attributes_assessed']:,}"
        )

        a, b, c = st.columns(3)

        a.metric(
            "Confirmed deficiencies",
            finding_metrics["confirmed_deficiencies"]
        )

        b.metric(
            "Assurance gaps",
            finding_metrics["assurance_gaps"]
        )

        c.metric(
            "Critical controls without full assurance",
            summary["critical_controls_not_effective"]
        )

        left, right = st.columns(2)

        with left:

            distribution_chart(
                assessment,
                "overall_conclusion",
                "Overall control assurance"
            )

        with right:

            distribution_chart(
                assessment,
                "operating_conclusion",
                "Operating effectiveness"
            )

        st.subheader("Control effectiveness register")

        st.dataframe(

            assessment[[
                "control_id",
                "control_name",
                "domain",
                "owner",
                "critical_control",
                "design_conclusion",
                "operating_conclusion",
                "overall_conclusion"
            ]],

            hide_index=True,
            use_container_width=True
        )

        download_csv(

            assessment,

            "Export complete control assessment",

            "control_assessment.csv"
        )


    # ========================================================
    # TAB 2 - DESIGN EFFECTIVENESS
    # ========================================================

    with tabs[1]:

        st.subheader("Test of Design")

        st.caption(
            "Evaluate whether each control is adequately "
            "designed to achieve its stated objective."
        )

        a, b, c = st.columns(3)

        a.metric(
            "Effective designs",
            summary["effective_designs"]
        )

        b.metric(
            "Design deficiencies",
            summary["design_deficiencies"]
        )

        c.metric(
            "Insufficient design evidence",
            summary["design_evidence_gaps"]
        )

        distribution_chart(

            assessment,

            "design_conclusion",

            "Design effectiveness assessment"
        )

        options = sorted(

            assessment["design_conclusion"].unique()
        )

        selected = st.multiselect(

            "Filter design conclusions",

            options,

            default=options,

            key="design_filter"
        )

        filtered = assessment[

            assessment["design_conclusion"].isin(selected)
        ]

        st.dataframe(

            filtered[[
                "control_id",
                "control_name",
                "design_pass_count",
                "design_fail_count",
                "design_unknown_count",
                "design_conclusion",
                "failed_design_criteria",
                "design_observation",
                "recommended_action"
            ]],

            hide_index=True,
            use_container_width=True
        )

        st.subheader("Individual design workpaper")

        selected_id = st.selectbox(

            "Select control for design review",

            assessment["control_id"].tolist(),

            key="design_control"
        )

        control = assessment[

            assessment["control_id"] == selected_id

        ].iloc[0]

        st.markdown(
            f"**Control:** {control['control_name']}"
        )

        st.markdown(
            f"**Workpaper:** {control['workpaper_id']}"
        )

        st.markdown(
            f"**Owner:** {control['owner']}"
        )

        criteria = [

            "objective_defined",

            "ownership_defined",

            "frequency_defined",

            "procedure_documented",

            "exception_handling_defined",

            "evidence_requirements_defined"
        ]

        workpaper = pd.DataFrame({

            "Design criterion": [

                item.replace("_", " ").title()

                for item in criteria
            ],

            "Assessment result": [

                control[item]

                for item in criteria
            ]
        })

        st.dataframe(

            workpaper,

            hide_index=True,

            use_container_width=True
        )

        st.markdown("**Audit observation**")

        st.write(control["design_observation"])

        st.markdown("**Recommended action**")

        st.write(control["recommended_action"])

        st.caption(
            f"Supporting evidence reference: "
            f"{control['evidence_id']}"
        )


    # ========================================================
    # TAB 3 - OPERATING EFFECTIVENESS
    # ========================================================

    with tabs[2]:

        st.subheader("Test of Operating Effectiveness")

        tested = summary["samples_tested"]

        failed = summary["failed_samples"]

        unknown = summary["unknown_samples"]

        passed = summary["passed_samples"]

        a, b, c, d = st.columns(4)

        a.metric(
            "Samples tested",
            tested
        )

        b.metric(
            "Passed samples",
            passed
        )

        c.metric(
            "Failed samples",
            failed
        )

        d.metric(
            "Insufficient evidence",
            unknown
        )

        a, b, c = st.columns(3)

        a.metric(
            "Observed sample failure rate",
            f"{failed / tested:.1%}" if tested else "N/A"
        )

        b.metric(
            "Evidence gap rate",
            f"{unknown / tested:.1%}" if tested else "N/A"
        )

        c.metric(
            "Controls with operating deficiencies",
            summary["operating_ineffective"]
        )

        distribution = pd.DataFrame({

            "Sample result": [

                "Pass",

                "Fail",

                "Insufficient Evidence"
            ],

            "Records": [

                passed,

                failed,

                unknown
            ]
        })

        fig = px.bar(

            distribution,

            x="Sample result",

            y="Records",

            color="Sample result",

            color_discrete_map=COLORS,

            text="Records",

            title="Sample testing outcomes"
        )

        fig.update_layout(

            showlegend=False,

            height=350
        )

        st.plotly_chart(

            fig,

            use_container_width=True
        )

        comparison = assessment.copy()

        comparison["Observed failure (%)"] = (

            comparison["observed_exception_rate"] * 100
        )

        comparison["Permitted threshold (%)"] = (

            comparison["max_exception_rate"] * 100
        )

        fig = px.bar(

            comparison,

            x="control_id",

            y=[

                "Observed failure (%)",

                "Permitted threshold (%)"
            ],

            barmode="group",

            title="Observed exceptions vs permitted threshold"
        )

        fig.update_layout(

            height=400,

            xaxis_title="Control",

            yaxis_title="Exception rate (%)"
        )

        st.plotly_chart(

            fig,

            use_container_width=True
        )

        st.subheader("Operating effectiveness register")

        st.dataframe(

            assessment[[
                "control_id",
                "population_size",
                "planned_sample_size",
                "samples_tested",
                "passed_samples",
                "failed_samples",
                "unknown_samples",
                "observed_exception_rate",
                "max_exception_rate",
                "operating_conclusion"
            ]].round(4),

            hide_index=True,

            use_container_width=True
        )

        st.caption(
            "Sample results describe synthetic tested records. "
            "They do not constitute statistical assurance "
            "over the full control population."
        )

        download_csv(

            samples,

            "Export operating sample results",

            "operating_sample_results.csv"
        )


    # ========================================================
    # TAB 4 - AUDIT FINDINGS
    # ========================================================

    with tabs[3]:

        st.subheader("Risk-informed audit findings")

        a, b, c, d = st.columns(4)

        a.metric(
            "Critical",
            finding_metrics["critical_findings"]
        )

        b.metric(
            "High",
            finding_metrics["high_findings"]
        )

        c.metric(
            "Medium",
            finding_metrics["medium_findings"]
        )

        d.metric(
            "Low",
            finding_metrics["low_findings"]
        )

        if findings.empty:

            st.success(
                "No findings generated under the "
                "implemented assessment criteria."
            )

        else:

            distribution = (

                findings["severity"]

                .value_counts()

                .reindex(

                    ["Critical", "High", "Medium", "Low"],

                    fill_value=0
                )

                .rename_axis("Severity")

                .reset_index(name="Findings")
            )

            fig = px.bar(

                distribution,

                x="Severity",

                y="Findings",

                color="Severity",

                color_discrete_map=COLORS,

                text="Findings",

                title="Audit finding severity"
            )

            fig.update_layout(

                showlegend=False,

                height=350
            )

            st.plotly_chart(

                fig,

                use_container_width=True
            )

            selected = st.multiselect(

                "Filter finding severity",

                ["Critical", "High", "Medium", "Low"],

                default=[

                    "Critical",

                    "High",

                    "Medium",

                    "Low"
                ]
            )

            filtered = findings[

                findings["severity"].isin(selected)
            ]

            st.dataframe(

                filtered[[
                    "finding_id",
                    "control_id",
                    "finding_title",
                    "severity",
                    "finding_type",
                    "remediation_owner",
                    "target_remediation_date",
                    "finding_status"
                ]],

                hide_index=True,

                use_container_width=True
            )

            st.subheader("Detailed audit finding")

            selected_id = st.selectbox(

                "Select finding",

                findings["finding_id"].tolist()
            )

            finding = findings[

                findings["finding_id"] == selected_id

            ].iloc[0]

            st.markdown(
                f"### {finding['finding_title']}"
            )

            a, b, c = st.columns(3)

            a.metric(
                "Severity",
                finding["severity"]
            )

            b.metric(
                "Remediation target",
                f"{finding['target_days']} days"
            )

            c.metric(
                "Linked residual risk exposure",
                f"${finding['linked_residual_eal_usd']:,.0f}"
            )

            fields = {

                "Assessment criteria":
                    "assessment_criteria",

                "Observed condition":
                    "condition",

                "Business impact":
                    "business_impact",

                "Related risk scenarios":
                    "related_risk_ids",

                "Root cause":
                    "root_cause_status",

                "Evidence references":
                    "evidence_references",

                "Framework reference":
                    "framework_reference",

                "Recommendation":
                    "recommendation",

                "Accountable owner":
                    "remediation_owner",

                "Target remediation date":
                    "target_remediation_date",

                "Management response":
                    "management_response",

                "Closure requirements":
                    "validation_requirement"
            }

            for label, column in fields.items():

                st.markdown(f"**{label}**")

                st.write(finding[column])

            st.warning(
                "Linked financial exposure is contextual. "
                "Do not aggregate exposure across findings "
                "because multiple controls can mitigate "
                "the same risk scenario."
            )

        download_csv(

            findings,

            "Export audit findings register",

            "audit_findings_register.csv"
        )


    # ========================================================
    # TAB 5 - AUDIT WORKPAPERS
    # ========================================================

    with tabs[4]:

        st.subheader("Sample-level audit workpapers")

        selected_control = st.selectbox(

            "Select control",

            assessment["control_id"].tolist(),

            key="workpaper_control"
        )

        selected_samples = samples[

            samples["control_id"] == selected_control
        ]

        selected_results = st.multiselect(

            "Filter sample outcomes",

            [

                "Pass",

                "Fail",

                "Insufficient Evidence"
            ],

            default=[

                "Pass",

                "Fail",

                "Insufficient Evidence"
            ]
        )

        filtered_samples = selected_samples[

            selected_samples["sample_conclusion"]

            .isin(selected_results)
        ]

        st.dataframe(

            filtered_samples[[
                "operating_evidence_id",
                "record_date",
                "criterion_1",
                "result_1",
                "criterion_2",
                "result_2",
                "criterion_3",
                "result_3",
                "sample_conclusion",
                "sample_findings"
            ]],

            hide_index=True,

            use_container_width=True
        )

        if not filtered_samples.empty:

            sample_id = st.selectbox(

                "Inspect individual evidence record",

                filtered_samples[
                    "operating_evidence_id"
                ].tolist()
            )

            record = filtered_samples[

                filtered_samples["operating_evidence_id"]

                == sample_id

            ].iloc[0]

            st.markdown(
                f"**Evidence ID:** {sample_id}"
            )

            st.markdown(
                f"**Source type:** {record['source_type']}"
            )

            st.markdown(
                f"**Record date:** {record['record_date']}"
            )

            criteria = []

            for number in range(1, 4):

                criteria.append({

                    "Testing criterion":

                        record[f"criterion_{number}"],

                    "Test result":

                        record[f"result_{number}"]
                })

            st.dataframe(

                pd.DataFrame(criteria),

                hide_index=True,

                use_container_width=True
            )

            st.markdown("**Sample conclusion**")

            st.write(record["sample_conclusion"])

            st.markdown("**Recorded observation**")

            st.write(record["observation"])

        download_csv(

            selected_samples,

            "Export selected control workpapers",

            f"{selected_control}_workpapers.csv"
        )


    # ========================================================
    # TAB 6 - EXISTING CONTROL MAPPING
    # ========================================================

    with tabs[5]:

        st.subheader("Control-to-evidence traceability")

        mapping = validate_mappings(

            raw,

            controls,

            evidence
        )

        a, b, c = st.columns(3)

        a.metric(
            "Defined controls",
            len(controls)
        )

        b.metric(
            "Illustrative evidence records",
            len(evidence)
        )

        c.metric(

            "Complete risk mappings",

            f"{int(mapping.mapping_complete.sum())}"

            f"/{len(mapping)}"
        )

        domains = st.multiselect(

            "Control domains",

            sorted(controls.domain.unique()),

            default=sorted(controls.domain.unique()),

            key="mapping_domains"
        )

        selected = controls[

            controls.domain.isin(domains)

        ].merge(

            evidence,

            on="control_id",

            how="left",

            suffixes=("_control", "_evidence")
        )

        st.dataframe(

            selected,

            hide_index=True,

            use_container_width=True
        )

        st.subheader("Mapping integrity")

        st.dataframe(

            mapping,

            hide_index=True,

            use_container_width=True
        )

        if mapping.mapping_complete.all():

            st.success(
                "All assessed risk references resolve "
                "to defined controls and evidence records."
            )

        else:

            st.error(
                "Unresolved control or evidence references."
            )

        download_csv(

            mapping,

            "Export control mapping review",

            "control_mapping_review.csv"
        )

    st.divider()

    st.caption(
        "All workpapers, control assessments and audit "
        "findings are synthetic. This application does "
        "not constitute an independent audit opinion."
    )
