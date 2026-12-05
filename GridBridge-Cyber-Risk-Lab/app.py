"""
GridBridge 2.0 - Cyber Risk Intelligence Lab

Enterprise Risk Management
Risk Governance
Security Assurance
Control Effectiveness
Audit Findings
Financial Risk Analysis

Independent GRC portfolio project.
All organizational information and results are synthetic.
"""

from __future__ import annotations

from pathlib import Path

import io
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from gridbridge.engine import (
    calculate_register,
    monte_carlo,
    validate_register,
    validate_mappings
)

from gridbridge.governance import (
    assess_risk_governance,
    governance_summary
)

from gridbridge.exceptions import assess_exceptions

from gridbridge.assurance_dashboard import (
    render_assurance_dashboard
)


BASE = Path(__file__).parent


# ============================================================
# APPLICATION CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="GridBridge | Risk Intelligence Lab",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)


st.markdown(
    """
    <style>

    .block-container {
        padding-top: 1.35rem;
        padding-bottom: 4rem;
    }

    [data-testid="stMetric"] {
        background: #13253a;
        border: 1px solid #294056;
        border-radius: 12px;
        padding: 15px 17px;
    }

    .hero {
        font-size: 13px;
        letter-spacing: 2px;
        color: #2bd9b3;
        font-weight: 700;
        text-transform: uppercase;
    }

    .subtitle {
        color: #9bb2c3;
        font-size: 15px;
    }

    .disclaimer {
        background: #192c3e;
        border-left: 4px solid #f0b85d;
        padding: 13px 17px;
        border-radius: 5px;
        margin-bottom: 14px;
        color: #d6e3e9;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# SHARED FUNCTIONS
# ============================================================

@st.cache_data
def get_initial_data():

    return (

        pd.read_csv(BASE / "data" / "risks.csv"),

        pd.read_csv(BASE / "data" / "controls.csv"),

        pd.read_csv(BASE / "data" / "evidence.csv")

    )


@st.cache_data(show_spinner=False)
def simulate_cached(
    payload,
    count,
    seed,
    correlation_proxy,
    target
):

    return monte_carlo(

        pd.read_json(
            io.StringIO(payload),
            orient="split"
        ),

        years=count,

        seed=seed,

        common_shock=correlation_proxy,

        target=target
    )


def money(value):

    if abs(value) >= 1e6:

        return f"${value / 1e6:,.2f}M"

    if abs(value) >= 1000:

        return f"${value / 1000:,.1f}K"

    return f"${value:,.0f}"


def heading(kicker, title, description):

    st.markdown(
        f'<div class="hero">{kicker}</div>',
        unsafe_allow_html=True
    )

    st.title(title)

    st.markdown(
        f'<div class="subtitle">{description}</div>',
        unsafe_allow_html=True
    )

    st.write("")


def download_csv(data, label, filename):

    st.download_button(

        label,

        data.to_csv(index=False).encode("utf-8"),

        file_name=filename,

        mime="text/csv",

        use_container_width=True
    )


# ============================================================
# LOAD APPLICATION DATA
# ============================================================

orig, controls, evidence = get_initial_data()


if "register" not in st.session_state:

    st.session_state.register = orig.copy()


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.title("◈ GRIDBRIDGE")

    st.caption(
        "CYBER RISK INTELLIGENCE LAB · v2.0"
    )

    page = st.radio(

        "Workspace",

        [

            "Executive Command Center",

            "Risk Register",

            "Risk Governance Center",

            "Risk Investigation",

            "Monte Carlo Stress Lab",

            "Control Assurance",

            "Methods & Exports"

        ]
    )

    st.divider()

    st.caption("DATA SOURCE")

    incoming = st.file_uploader(

        "Import compatible risk register CSV",

        type=["csv"],

        key=(
            f"upload_"
            f"{st.session_state.get('upload_revision', 0)}"
        ),

        help=(
            "Uploads are processed within "
            "the application session."
        )
    )

    if incoming is not None:

        upload_id = (
            incoming.name,
            incoming.size
        )

        if st.session_state.get(
            "last_upload"
        ) != upload_id:

            try:

                loaded = pd.read_csv(incoming)

                st.session_state.register = (
                    validate_register(loaded)
                )

                st.session_state.last_upload = (
                    upload_id
                )

                st.session_state.editor_revision = (

                    st.session_state.get(
                        "editor_revision", 0
                    ) + 1

                )

                st.success(
                    f"Loaded {len(loaded)} scenarios"
                )

            except Exception as exc:

                st.error(
                    f"Import rejected: {exc}"
                )


    if st.button(

        "↺ Reset to synthetic sample",

        use_container_width=True

    ):

        st.session_state.register = orig.copy()

        st.session_state.last_upload = None

        st.session_state.upload_revision = (

            st.session_state.get(
                "upload_revision", 0
            ) + 1

        )

        st.session_state.editor_revision = (

            st.session_state.get(
                "editor_revision", 0
            ) + 1

        )

        st.rerun()


    st.divider()

    st.caption("MODEL DISCLOSURE")

    st.warning(

        "100% synthetic organization and data. "
        "This model is illustrative, not certified, "
        "calibrated, or an audit opinion.",

        icon="⚠️"
    )


# ============================================================
# VALIDATE THE RISK REGISTER
# ============================================================

try:

    raw = validate_register(
        st.session_state.register
    )

    assessed = calculate_register(raw)

except Exception as exc:

    st.error(
        f"Risk register could not be assessed: {exc}"
    )

    st.stop()


# ============================================================
# WORKSPACE 1 - EXECUTIVE COMMAND CENTER
# ============================================================

if page == "Executive Command Center":

    heading(

        "01 / Enterprise view",

        "Executive Command Center",

        "Prioritize material exposure, compare risk "
        "limits and identify management decisions."
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(

        "Inherent annualized loss",

        money(
            assessed.inherent_eal_usd.sum()
        )
    )

    c2.metric(

        "Residual annualized loss",

        money(
            assessed.residual_eal_usd.sum()
        ),

        delta=money(

            assessed.residual_eal_usd.sum()

            - assessed.inherent_eal_usd.sum()

        ),

        delta_color="inverse"
    )

    c3.metric(

        "Above scenario appetite",

        f"{int(assessed.exceeds_appetite.sum())}"
        f" / {len(assessed)}"
    )

    c4.metric(

        "Modeled treatment opportunity",

        money(
            assessed.modeled_annual_benefit_usd.sum()
        )
    )

    st.markdown(

        '<div class="disclaimer">'
        'Annualized expected loss is a synthetic model '
        'expectation, not a forecast or observed '
        'financial loss. Scenario totals assume additive '
        'exposures; shared dependencies may produce overlap.'
        '</div>',

        unsafe_allow_html=True
    )

    a, b = st.columns([1.25, 1])

    with a:

        top = assessed.nlargest(

            8,

            "residual_eal_usd"

        ).sort_values(
            "residual_eal_usd"
        )

        fig = go.Figure(

            go.Bar(

                x=top.residual_eal_usd,

                y=(
                    top.risk_id
                    + " · "
                    + top.scenario.str.slice(0, 42)
                ),

                orientation="h",

                marker_color="#2bd9b3"
            )
        )

        fig.update_layout(

            title="Most material risk scenarios · residual EAL",

            xaxis_title="USD / year",

            height=455,

            margin=dict(
                l=6,
                r=8,
                t=50,
                b=30
            )
        )

        st.plotly_chart(

            fig,

            use_container_width=True
        )


    with b:

        heat = np.zeros(
            (5, 5),
            dtype=int
        )

        for row in assessed.itertuples():

            heat[

                5 - row.impact_1_5,

                row.likelihood_1_5 - 1

            ] += 1


        fig = go.Figure(

            go.Heatmap(

                z=heat,

                x=[1, 2, 3, 4, 5],

                y=[5, 4, 3, 2, 1],

                colorscale="YlOrRd",

                text=heat,

                texttemplate="%{text}",

                hovertemplate=(
                    "Likelihood %{x} / Impact %{y}: "
                    "%{z} scenarios<extra></extra>"
                )
            )
        )

        fig.update_layout(

            title="Residual 5 × 5 qualitative heat map",

            xaxis_title="Likelihood score",

            yaxis_title="Severity score",

            height=455
        )

        st.plotly_chart(

            fig,

            use_container_width=True
        )


    grouped = assessed.groupby(

        "business_service",

        as_index=False

    ).agg(

        inherent=(
            "inherent_eal_usd",
            "sum"
        ),

        residual=(
            "residual_eal_usd",
            "sum"
        ),

        scenarios=(
            "risk_id",
            "size"
        )
    )

    fig = go.Figure()

    fig.add_bar(

        name="Inherent",

        x=grouped.business_service,

        y=grouped.inherent,

        marker_color="#5f7d9a"
    )

    fig.add_bar(

        name="Residual",

        x=grouped.business_service,

        y=grouped.residual,

        marker_color="#2bd9b3"
    )

    fig.update_layout(

        title="Exposure by business service",

        barmode="group",

        yaxis_title="Synthetic annual EAL (USD)",

        height=350
    )

    st.plotly_chart(

        fig,

        use_container_width=True
    )


    st.subheader(
        "Decisions requiring attention"
    )

    flagged = assessed.loc[

        assessed.exceeds_appetite

    ].sort_values(

        "appetite_ratio",

        ascending=False
    )

    st.dataframe(

        flagged[[

            "risk_id",

            "scenario",

            "owner",

            "status",

            "residual_eal_usd",

            "appetite_eal_usd",

            "appetite_ratio",

            "due_date"

        ]].rename(

            columns={

                "residual_eal_usd":
                    "Residual EAL (USD)",

                "appetite_eal_usd":
                    "Appetite (USD)",

                "appetite_ratio":
                    "Breach multiple"

            }
        ),

        hide_index=True,

        use_container_width=True
    )


# ============================================================
# WORKSPACE 2 - RISK REGISTER
# ============================================================

elif page == "Risk Register":

    heading(

        "02 / Risk register",

        "Interactive Risk Register",

        "Filter exposures and edit assessment assumptions."
    )

    x, y, z = st.columns(3)

    services = x.multiselect(

        "Business services",

        sorted(
            raw.business_service.unique()
        ),

        default=sorted(
            raw.business_service.unique()
        )
    )

    domains = y.multiselect(

        "Risk domains",

        sorted(
            raw.risk_domain.unique()
        ),

        default=sorted(
            raw.risk_domain.unique()
        )
    )

    tiers = z.multiselect(

        "Residual tiers",

        [
            "Critical",
            "High",
            "Moderate",
            "Low"
        ],

        default=[
            "Critical",
            "High",
            "Moderate",
            "Low"
        ]
    )

    subset = assessed[

        assessed.business_service.isin(services)

        & assessed.risk_domain.isin(domains)

        & assessed.tier.isin(tiers)
    ]

    st.dataframe(

        subset[[

            "risk_id",

            "scenario",

            "business_service",

            "owner",

            "status",

            "annual_frequency",

            "mean_severity_usd",

            "evidence_confidence",

            "inherent_eal_usd",

            "residual_eal_usd",

            "score_1_25",

            "tier",

            "exceeds_appetite"

        ]],

        hide_index=True,

        use_container_width=True,

        height=380
    )


    st.caption(

        "Edit frequencies, severity, control effectiveness, "
        "evidence confidence and investment assumptions. "
        "Changes apply to the current browser session."
    )

    editable = [

        "risk_id",

        "scenario",

        "business_service",

        "owner",

        "annual_frequency",

        "mean_severity_usd",

        "severity_sigma",

        "preventive_effectiveness",

        "responsive_effectiveness",

        "evidence_confidence",

        "target_preventive",

        "target_responsive",

        "annual_treatment_cost_usd",

        "appetite_eal_usd",

        "due_date"

    ]

    changed = st.data_editor(

        raw[editable],

        hide_index=True,

        use_container_width=True,

        num_rows="fixed",

        disabled=["risk_id"],

        key=(

            f"risk_data_editor_"

            f"{st.session_state.get('editor_revision', 0)}"

        ),

        height=350
    )


    col1, col2 = st.columns(2)

    with col1:

        if st.button(

            "Apply assessment edits",

            type="primary",

            use_container_width=True

        ):

            merged = raw.copy()

            for col in editable:

                if col != "risk_id":

                    merged[col] = (
                        changed[col].to_numpy()
                    )

            try:

                st.session_state.register = (
                    validate_register(merged)
                )

                st.session_state.editor_revision = (

                    st.session_state.get(
                        "editor_revision", 0
                    ) + 1

                )

                st.success(
                    "Assessment edits applied."
                )

                st.rerun()

            except Exception as exc:

                st.error(
                    f"Changes not applied: {exc}"
                )


    with col2:

        download_csv(

            raw,

            "Export editable risk register",

            "gridbridge_risk_register.csv"
        )


    st.info(

        "Preserve original sample data and document "
        "revised assumptions separately for reproducibility."
    )


# ============================================================
# WORKSPACE 3 - RISK GOVERNANCE CENTER
# ============================================================

elif page == "Risk Governance Center":

    heading(

        "03 / Enterprise risk governance",

        "Risk Governance Center",

        "Risk appetite, tolerance, management escalation "
        "and formal risk acceptance."
    )

    assessment_date = st.date_input(

        "Governance assessment date",

        value=pd.Timestamp(
            "2026-12-02"
        ).date()
    )

    st.caption(

        "Synthetic assessment date. Change the date to "
        "evaluate exception expiration and overdue reviews."
    )


    try:

        governance = assess_risk_governance(raw)

        exceptions = assess_exceptions(

            as_of=assessment_date,

            risks=raw
        )

        summary = governance_summary(
            governance
        )

    except Exception as exc:

        st.error(

            f"Governance assessment could not "
            f"be completed: {exc}"
        )

        st.stop()


    c1, c2, c3, c4 = st.columns(4)

    c1.metric(

        "Risks assessed",

        summary["total_risks"]
    )

    c2.metric(

        "Require escalation",

        summary["escalation_required"]
    )

    c3.metric(

        "Critical exposure",

        summary["critical_exposure"]
    )

    c4.metric(

        "Exception policy findings",

        int(
            exceptions["finding_count"].sum()
        )
    )

    st.divider()


    tab1, tab2, tab3 = st.tabs([

        "Risk Appetite & Tolerance",

        "Management Escalation",

        "Risk Acceptance & Exceptions"

    ])


    classifications = [

        "Within Appetite",

        "Above Appetite",

        "Outside Tolerance",

        "Critical Exposure"

    ]


    colors = {

        "Within Appetite": "#22c55e",

        "Above Appetite": "#eab308",

        "Outside Tolerance": "#f97316",

        "Critical Exposure": "#ef4444"

    }


    # --------------------------------------------------------
    # RISK APPETITE AND TOLERANCE
    # --------------------------------------------------------

    with tab1:

        st.subheader(
            "Enterprise risk appetite assessment"
        )

        a, b, c = st.columns(3)

        a.metric(

            "Exposure exceeding appetite",

            money(
                summary["total_appetite_excess_usd"]
            )
        )

        b.metric(

            "Exposure exceeding tolerance",

            money(
                summary["total_tolerance_excess_usd"]
            )
        )

        c.metric(

            "Within appetite",

            f"{summary['within_appetite']}"
            f" / {summary['total_risks']}"
        )

        st.caption(

            "Financial amounts represent summed positive "
            "scenario-level excesses, not independently "
            "validated enterprise losses."
        )

        distribution = pd.DataFrame({

            "Classification": classifications,

            "Risk scenarios": [

                int(

                    (

                        governance[
                            "governance_classification"
                        ]

                        == classification

                    ).sum()
                )

                for classification in classifications
            ]
        })


        left, right = st.columns(2)

        with left:

            fig = px.bar(

                distribution,

                x="Classification",

                y="Risk scenarios",

                color="Classification",

                color_discrete_map=colors,

                text="Risk scenarios",

                title="Risk governance classification"
            )

            fig.update_layout(

                showlegend=False,

                height=370,

                xaxis_title=None
            )

            st.plotly_chart(

                fig,

                use_container_width=True
            )


        with right:

            exposure = governance.sort_values(

                "appetite_utilization_pct"
            )

            fig = px.bar(

                exposure,

                x="appetite_utilization_pct",

                y="risk_id",

                orientation="h",

                color="governance_classification",

                color_discrete_map=colors,

                hover_data=["scenario"],

                title="Risk appetite utilization"
            )

            fig.add_vline(

                x=100,

                line_dash="dash",

                line_color="#eab308",

                annotation_text="Appetite",

                annotation_position="top left"
            )

            fig.add_vline(

                x=125,

                line_dash="dash",

                line_color="#f97316",

                annotation_text="Tolerance",

                annotation_position="bottom right"
            )

            fig.update_layout(

                height=370,

                showlegend=False,

                xaxis_title="Appetite utilization (%)",

                yaxis_title=None
            )

            st.plotly_chart(

                fig,

                use_container_width=True
            )


        st.subheader(

            "Risk appetite and tolerance register"
        )

        selected_classes = st.multiselect(

            "Filter governance classifications",

            classifications,

            default=classifications
        )

        filtered = governance[

            governance[
                "governance_classification"
            ].isin(selected_classes)
        ]

        st.dataframe(

            filtered[[

                "risk_id",

                "scenario",

                "owner",

                "residual_eal_usd",

                "appetite_eal_usd",

                "tolerance_limit_usd",

                "appetite_utilization_pct",

                "governance_classification"

            ]].round(2),

            hide_index=True,

            use_container_width=True
        )


        with st.expander(

            "Enterprise risk governance policy"
        ):

            policy = pd.read_csv(

                BASE

                / "data"

                / "governance_policy.csv"
            )

            st.dataframe(

                policy,

                hide_index=True,

                use_container_width=True
            )

            st.info(

                "The tolerance threshold and escalation "
                "rules are fictional organizational policies, "
                "not mandatory NIST thresholds."
            )


    # --------------------------------------------------------
    # MANAGEMENT ESCALATION
    # --------------------------------------------------------

    with tab2:

        st.subheader(
            "Management accountability"
        )

        escalation = governance[

            governance["escalation_required"]

        ].sort_values(

            "appetite_ratio",

            ascending=False
        )

        if escalation.empty:

            st.success(

                "No assessed scenarios exceed risk tolerance."
            )

        else:

            st.warning(

                f"{len(escalation)} risk scenarios require "
                f"formal management escalation."
            )


        authority = (

            governance.groupby(
                "approval_authority"
            )

            .size()

            .reset_index(
                name="Assigned risks"
            )
        )

        fig = px.bar(

            authority,

            x="Assigned risks",

            y="approval_authority",

            orientation="h",

            text="Assigned risks",

            color_discrete_sequence=[
                "#2bd9b3"
            ],

            title="Risk decision authority"
        )

        fig.update_layout(

            height=320,

            yaxis_title=None
        )

        st.plotly_chart(

            fig,

            use_container_width=True
        )

        st.subheader(

            "Management escalation register"
        )

        st.dataframe(

            escalation[[

                "risk_id",

                "scenario",

                "owner",

                "governance_classification",

                "residual_eal_usd",

                "appetite_utilization_pct",

                "approval_authority",

                "required_action",

                "review_frequency_days"

            ]].round(2),

            hide_index=True,

            use_container_width=True
        )


        st.subheader(

            "Individual risk decision"
        )

        selected_risk = st.selectbox(

            "Select risk for management review",

            governance["risk_id"].tolist()
        )

        if selected_risk is not None:

            risk = governance[

                governance["risk_id"]

                == selected_risk

            ].iloc[0]

            st.markdown(

                f"**Scenario:** {risk['scenario']}"
            )

            st.markdown(

                f"**Risk owner:** {risk['owner']}"
            )

            st.markdown(

                f"**Classification:** "
                f"{risk['governance_classification']}"
            )

            a, b, c = st.columns(3)

            a.metric(

                "Residual exposure",

                money(
                    risk["residual_eal_usd"]
                )
            )

            b.metric(

                "Risk appetite",

                money(
                    risk["appetite_eal_usd"]
                )
            )

            c.metric(

                "Review frequency",

                f"{risk['review_frequency_days']} days"
            )

            st.markdown(

                f"**Decision authority:** "
                f"{risk['approval_authority']}"
            )

            st.info(

                f"Required management action: "
                f"{risk['required_action']}"
            )


        download_csv(

            escalation,

            "Export management escalation register",

            "management_escalation_register.csv"
        )


    # --------------------------------------------------------
    # RISK ACCEPTANCE AND EXCEPTIONS
    # --------------------------------------------------------

    with tab3:

        st.subheader(

            "Risk acceptance and exception oversight"
        )

        st.caption(

            "The exception register contains fixed synthetic "
            "case records. Imported registers may contain "
            "unmatched or reused risk IDs. Review mappings "
            "before interpreting approval validation results."
        )

        exception_counts = (

            exceptions["validation_status"]

            .value_counts()
        )

        a, b, c, d = st.columns(4)

        a.metric(

            "Exception records",

            len(exceptions)
        )

        b.metric(

            "Awaiting decision",

            int(

                exception_counts.get(
                    "Awaiting Decision", 0
                )
            )
        )

        c.metric(

            "Expired exceptions",

            int(

                exception_counts.get(
                    "Expired", 0
                )
            )
        )

        d.metric(

            "Policy findings",

            int(
                exceptions["finding_count"].sum()
            )
        )


        exception_distribution = (

            exception_counts

            .rename_axis(
                "Validation status"
            )

            .reset_index(
                name="Records"
            )
        )

        fig = px.bar(

            exception_distribution,

            x="Validation status",

            y="Records",

            color="Validation status",

            text="Records",

            title="Management decision validation",

            color_discrete_map={

                "Awaiting Decision": "#64748b",

                "Policy Violation": "#f97316",

                "Expired": "#ef4444",

                "Valid Approval": "#22c55e",

                "Rejected": "#94a3b8",

                "Active Exception": "#2bd9b3",

                "Invalid Record": "#dc2626"

            }
        )

        fig.update_layout(

            showlegend=False,

            height=330
        )

        st.plotly_chart(

            fig,

            use_container_width=True
        )


        st.subheader(

            "Risk acceptance register"
        )

        st.dataframe(

            exceptions[[

                "exception_id",

                "risk_id",

                "decision",

                "status",

                "validation_status",

                "policy_findings",

                "approval_authority_recorded",

                "approval_authority_required",

                "expiration_date",

                "next_review_date"

            ]],

            hide_index=True,

            use_container_width=True
        )


        st.subheader(

            "Governance findings requiring attention"
        )

        findings = exceptions[

            exceptions["finding_count"] > 0
        ]

        if findings.empty:

            st.success(

                "No deficiencies identified under "
                "the implemented validation rules."
            )

        else:

            for _, finding in findings.iterrows():

                with st.expander(

                    f"{finding['exception_id']} | "

                    f"{finding['risk_id']} | "

                    f"{finding['validation_status']}"

                ):

                    st.markdown(

                        f"**Business justification:** "

                        f"{finding['business_justification']}"
                    )

                    st.markdown(

                        f"**Recorded compensating controls:** "

                        f"{finding['compensating_controls']}"
                    )

                    st.markdown(

                        f"**Accountable owner:** "

                        f"{finding['risk_owner']}"
                    )

                    for issue in finding[

                        "policy_findings"

                    ].split("; "):

                        st.error(issue)


        st.caption(

            "Validation checks documented requirements. "
            "It does not verify approval authenticity or "
            "compensating control effectiveness."
        )

        download_csv(

            exceptions,

            "Export exception validation results",

            "exception_validation_results.csv"
        )


    st.divider()

    download_csv(

        governance,

        "Export complete governance assessment",

        "governance_assessment.csv"
    )

    st.info(

        "All governance decisions and exceptions "
        "are synthetic assessment scenarios."
    )


# ============================================================
# WORKSPACE 4 - RISK INVESTIGATION
# ============================================================

elif page == "Risk Investigation":

    heading(

        "04 / Investigation workbench",

        "Risk Investigation",

        "Trace risk scenarios to controls, evidence "
        "and business consequences."
    )

    labels = {

        row.risk_id:

            f"{row.risk_id} · {row.scenario}"

        for row in raw.itertuples()
    }

    selection = st.selectbox(

        "Investigate scenario",

        list(labels),

        format_func=lambda key: labels[key]
    )

    if selection is None:

        st.info(
            "No risk scenarios available."
        )

        st.stop()


    risk = raw[

        raw.risk_id == selection

    ].iloc[0]

    r = assessed[

        assessed.risk_id == selection

    ].iloc[0]


    left, right = st.columns([1.1, 1])

    with left:

        st.subheader(

            "Structured risk statement"
        )

        st.markdown(

            f"**Threat:** {risk.threat}"
        )

        st.markdown(

            f"**Control weakness:** {risk.weakness}"
        )

        st.markdown(

            f"**Business consequence:** "
            f"{risk.business_impact}"
        )

        st.markdown(

            f"**Accountable owner:** {risk.owner}"

            f" · **Treatment:** {risk.treatment}"
        )

        st.markdown(

            f"**Indicative CSF outcomes:** "
            f"`{risk.csf_2_outcomes}`"
        )

        st.caption(

            f"Control refs: {risk.control_ids}"

            f" · Evidence refs: {risk.evidence_ids}"
        )


    with right:

        a, b, c = st.columns(3)

        a.metric(

            "Inherent EAL",

            money(
                r.inherent_eal_usd
            )
        )

        b.metric(

            "Residual EAL",

            money(
                r.residual_eal_usd
            )
        )

        c.metric(

            "Risk limit",

            money(
                r.appetite_eal_usd
            )
        )

        if r.exceeds_appetite:

            st.error(

                f"Modeled exposure is "
                f"{r.appetite_ratio:.1f}× "
                f"the assigned risk appetite."
            )

        else:

            st.success(

                "Modeled exposure is within risk appetite."
            )


    st.divider()

    st.subheader(

        "Interactive control hypothesis"
    )

    st.caption(

        "These are counterfactual assumptions, "
        "not measured security improvements."
    )

    a, b, c = st.columns(3)

    p = a.slider(

        "Preventive efficacy",

        0.0,

        1.0,

        float(
            risk.preventive_effectiveness
        ),

        0.01
    )

    q = b.slider(

        "Responsive efficacy",

        0.0,

        1.0,

        float(
            risk.responsive_effectiveness
        ),

        0.01
    )

    conf = c.slider(

        "Evidence confidence",

        0.0,

        1.0,

        float(
            risk.evidence_confidence
        ),

        0.01
    )

    hypothetical = raw[

        raw.risk_id == selection

    ].copy()

    hypothetical.loc[

        :, "preventive_effectiveness"

    ] = p

    hypothetical.loc[

        :, "responsive_effectiveness"

    ] = q

    hypothetical.loc[

        :, "evidence_confidence"

    ] = conf


    tested = calculate_register(

        hypothetical

    ).iloc[0]


    m1, m2, m3 = st.columns(3)

    m1.metric(

        "Hypothetical annual EAL",

        money(
            tested.residual_eal_usd
        )
    )

    m2.metric(

        "Difference vs baseline",

        money(

            tested.residual_eal_usd

            - r.residual_eal_usd
        ),

        delta=money(

            tested.residual_eal_usd

            - r.residual_eal_usd
        ),

        delta_color="inverse"
    )

    m3.metric(

        "Appetite breach?",

        "YES" if tested.exceeds_appetite else "NO"
    )


    chart = go.Figure(

        go.Bar(

            x=[

                "Inherent",

                "Current residual",

                "Hypothetical residual",

                "Defined appetite"

            ],

            y=[

                r.inherent_eal_usd,

                r.residual_eal_usd,

                tested.residual_eal_usd,

                r.appetite_eal_usd

            ],

            marker_color=[

                "#63748d",

                "#2bd9b3",

                "#76b8ee",

                "#f0b85d"

            ]
        )
    )

    chart.update_layout(

        yaxis_title="USD/year",

        height=300
    )

    st.plotly_chart(

        chart,

        use_container_width=True
    )

    st.markdown(

        "**Assurance interpretation:** Evidence confidence "
        "is a manually assigned discount factor. Real "
        "assessments require population definition, "
        "independent sampling, testing and traceable artifacts."
    )


# ============================================================
# WORKSPACE 5 - MONTE CARLO STRESS LAB
# ============================================================

elif page == "Monte Carlo Stress Lab":

    heading(

        "05 / Quantitative stress testing",

        "Monte Carlo Stress Lab",

        "Evaluate annual loss distributions, severe loss "
        "outcomes and proposed control improvements."
    )

    a, b, c = st.columns(3)

    years = a.slider(

        "Simulated years",

        1000,

        30000,

        10000,

        1000
    )

    shock = b.slider(

        "Shared annual threat volatility",

        0.0,

        1.2,

        0.35,

        0.05,

        help=(

            "Sensitivity parameter for common annual "
            "event-frequency shocks; not empirical calibration."
        )
    )

    seed = c.number_input(

        "Random seed",

        min_value=0,

        max_value=999999,

        value=42,

        step=1
    )

    simulate_targets = st.checkbox(

        "Compare proposed controls to current residual posture",

        value=True
    )

    payload = raw.to_json(

        orient="split"
    )


    with st.spinner(

        "Simulating annual events and severity..."

    ):

        now = simulate_cached(

            payload,

            years,

            int(seed),

            shock,

            False
        )

        target = (

            simulate_cached(

                payload,

                years,

                int(seed),

                shock,

                True
            )

            if simulate_targets

            else None
        )


    m1, m2, m3, m4 = st.columns(4)

    m1.metric(

        "Modeled mean annual loss",

        money(
            now["mean"]
        )
    )

    m2.metric(

        "95th percentile annual loss",

        money(
            now["p95"]
        )
    )

    m3.metric(

        "99th percentile annual loss",

        money(
            now["p99"]
        )
    )

    m4.metric(

        "Probability of zero annual loss",

        f"{now['prob_no_loss']:.1%}"
    )


    fig = go.Figure()

    fig.add_trace(

        go.Histogram(

            x=now["annual_losses"],

            name="Current residual",

            opacity=0.70,

            marker_color="#2bd9b3",

            histnorm="probability",

            nbinsx=55
        )
    )

    if target is not None:

        fig.add_trace(

            go.Histogram(

                x=target["annual_losses"],

                name="Proposed controls",

                opacity=0.58,

                marker_color="#75b7ed",

                histnorm="probability",

                nbinsx=55
            )
        )


    fig.update_layout(

        barmode="overlay",

        title="Simulated distribution of annual portfolio loss",

        xaxis_title="Annual loss (USD)",

        yaxis_title="Proportion of simulated years",

        height=415
    )

    st.plotly_chart(

        fig,

        use_container_width=True
    )


    if target is not None:

        x, y, z = st.columns(3)

        x.metric(

            "Proposed mean annual loss",

            money(
                target["mean"]
            )
        )

        y.metric(

            "Simulated mean reduction",

            money(

                now["mean"]

                - target["mean"]
            )
        )

        z.metric(

            "Annual proposed control cost",

            money(

                assessed.annual_treatment_cost_usd.sum()
            )
        )

        st.caption(

            "Target control effectiveness values are "
            "proposals, not verified implementations."
        )


    st.subheader(

        "Uncertainty and limitations"
    )

    st.markdown(

        "The model uses Poisson event counts, lognormal "
        "event severity and a shared annual frequency shock. "
        "Percentile statistics are simulated stress results, "
        "not guarantees. Overlapping losses, dependencies "
        "and changing exposures may be underestimated. "
        "Inputs are fictional and not empirically calibrated."
    )


# ============================================================
# WORKSPACE 6 - CONTROL ASSURANCE CENTER
# NEW MODULE 2 INTEGRATION
# ============================================================

elif page == "Control Assurance":

    render_assurance_dashboard(

        raw,

        controls,

        evidence

    )


# ============================================================
# WORKSPACE 7 - METHODS AND EXPORTS
# ============================================================

elif page == "Methods & Exports":

    heading(

        "07 / Reproducible methods",

        "Methods & Exports",

        "Review assessment methodology and download "
        "structured GRC deliverables."
    )


    st.subheader(

        "Risk quantification methodology"
    )

    st.latex(

        r"\mathrm{Inherent\ EAL}_i = \lambda_i \times \bar{L}_i"
    )

    st.latex(

        r"\lambda_{res,i}=\lambda_i(1-e_{prev,i}\,c_i)"
    )

    st.latex(

        r"\bar{L}_{res,i}=\bar{L}_i(1-e_{resp,i}\,c_i)"
    )

    st.latex(

        r"\mathrm{Residual\ EAL}_i=\lambda_{res,i}\bar{L}_{res,i}"
    )

    st.markdown(

        "Here, event frequency, mean severity, estimated "
        "control effectiveness and evidence confidence "
        "are model inputs. These equations are project-specific "
        "modeling choices, not NIST-prescribed formulas."
    )


    st.divider()

    st.subheader(

        "Enterprise risk governance methodology"
    )

    st.markdown(

        """
        - Compare residual annual expected loss against
          scenario-specific risk appetite.

        - Apply the fictional 125% tolerance threshold.

        - Assign management decision authority.

        - Evaluate risk acceptance and exception records.

        - Identify expired exceptions and overdue reviews.
        """
    )


    st.divider()

    st.subheader(

        "Control assurance methodology"
    )

    st.markdown(

        """
        - Evaluate six control design criteria.

        - Assess three operational testing attributes
          per selected sample.

        - Compare observed exception rates against
          engagement-specific thresholds.

        - Distinguish confirmed deficiencies from
          insufficient evidence.

        - Connect control findings to associated
          business risks.

        - Assign remediation owners and target dates.

        - Require corrective action evidence and
          retesting before finding closure.
        """
    )

    st.info(

        "Control assurance uses the fixed synthetic "
        "engagement datasets. Its results do not establish "
        "independent assurance over a real organization."
    )


    st.divider()

    st.subheader(

        "Download current risk artifacts"
    )

    a, b, c = st.columns(3)

    with a:

        download_csv(

            raw,

            "Risk assessment CSV",

            "risk_assessment.csv"
        )

    with b:

        download_csv(

            assessed,

            "Computed risk metrics",

            "risk_metrics.csv"
        )

    with c:

        download_csv(

            validate_mappings(
                raw,
                controls,
                evidence
            ),

            "Control mapping CSV",

            "control_mapping_review.csv"
        )


    st.subheader(

        "Download generated assessment reports"
    )

    report_files = {

        "Governance assessment":
            "governance_assessment.csv",

        "Exception assessment":
            "exception_assessment.csv",

        "Control effectiveness assessment":
            "control_assessment.csv",

        "Operating sample results":
            "operating_sample_results.csv",

        "Control assessment summary":
            "control_assessment_summary.csv",

        "Audit findings register":
            "audit_findings_register.csv",

        "Audit findings summary":
            "audit_findings_summary.csv"

    }

    st.caption(

        "These files are snapshots generated by the "
        "command-line assessment engines. They may differ "
        "from current browser-session assumptions."
    )

    for label, filename in report_files.items():

        report_path = (

            BASE

            / "outputs"

            / filename
        )

        if report_path.exists():

            st.download_button(

                label=f"Download {label}",

                data=report_path.read_bytes(),

                file_name=filename,

                mime="text/csv",

                key=f"report_{filename}",

                use_container_width=True
            )

        else:

            st.caption(

                f"{label}: report not yet generated."
            )


    st.divider()

    st.subheader(

        "Reference documentation"
    )

    st.markdown(

        """
        - `docs/CASE_STUDY.md`
        - `docs/METHODOLOGY.md`
        - `docs/THREAT_MODEL.md`
        - `docs/ARCHITECTURE.md`
        - `docs/EXECUTIVE_BRIEF.md`

        All assessment assumptions, limitations and
        synthetic evidence should remain traceable
        to the corresponding project documentation.
        """
    )


# ============================================================
# APPLICATION FOOTER
# ============================================================

st.divider()

st.caption(

    "GridBridge Energy Analytics · "

    "Cybersecurity Governance, Risk & Security Assurance · "

    "Independent GRC Portfolio Lab · "

    "Synthetic case study · "

    "Not a real organizational audit or assurance opinion"
)
