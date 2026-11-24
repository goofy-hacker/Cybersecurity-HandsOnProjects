"""GridBridge Risk Intelligence Lab — offline interactive Streamlit dashboard."""
from __future__ import annotations
from pathlib import Path
import io
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from gridbridge.engine import calculate_register, monte_carlo, validate_register, validate_mappings

BASE = Path(__file__).parent
st.set_page_config(page_title='GridBridge | Risk Intelligence Lab', page_icon='🛡️', layout='wide', initial_sidebar_state='expanded')
st.markdown('''<style>
.block-container {padding-top: 1.35rem; padding-bottom: 4rem;}
[data-testid="stMetric"] {background: #13253a; border: 1px solid #294056; border-radius: 12px; padding: 15px 17px;}
.hero {font-size: 13px;letter-spacing: 2px;color:#2bd9b3;font-weight:700;text-transform:uppercase;}
.subtitle {color: #9bb2c3;font-size: 15px;}
.disclaimer {background:#192c3e;border-left:4px solid #f0b85d;padding:13px 17px;border-radius:5px;margin-bottom:14px;color:#d6e3e9;}
</style>''', unsafe_allow_html=True)

@st.cache_data
def get_initial_data():
    return (pd.read_csv(BASE/'data'/'risks.csv'),
            pd.read_csv(BASE/'data'/'controls.csv'),
            pd.read_csv(BASE/'data'/'evidence.csv'))

@st.cache_data(show_spinner=False)
def simulate_cached(payload: str, count: int, seed: int, correlation_proxy: float, target: bool):
    return monte_carlo(pd.read_json(io.StringIO(payload), orient='split'),
                       years=count, seed=seed, common_shock=correlation_proxy, target=target)

def money(value: float) -> str:
    return f'${value/1e6:,.2f}M' if abs(value)>=1e6 else f'${value/1000:,.1f}K' if abs(value)>=1000 else f'${value:,.0f}'

def heading(kicker: str, title: str, description: str):
    st.markdown(f'<div class="hero">{kicker}</div>', unsafe_allow_html=True)
    st.title(title)
    st.markdown(f'<div class="subtitle">{description}</div>', unsafe_allow_html=True)
    st.write('')

orig, controls, evidence = get_initial_data()
if 'register' not in st.session_state:
    st.session_state.register = orig.copy()

with st.sidebar:
    st.title('◈ GRIDBRIDGE')
    st.caption('CYBER RISK INTELLIGENCE LAB · v1.0')
    page = st.radio('Workspace', [
        'Executive Command Center', 'Risk Register', 'Risk Investigation',
        'Monte Carlo Stress Lab', 'Control Assurance', 'Methods & Exports'
    ])
    st.divider()
    st.caption('DATA SOURCE')
    incoming = st.file_uploader('Import compatible risk register CSV', type=['csv'], key=f"upload_{st.session_state.get('upload_revision',0)}", help='Uploads are processed in memory, not sent to an application backend.')
    if incoming is not None:
        upload_id = (incoming.name, incoming.size)
        if st.session_state.get('last_upload') != upload_id:
            try:
                loaded = pd.read_csv(incoming)
                st.session_state.register = validate_register(loaded)
                st.session_state.last_upload = upload_id
                st.session_state.editor_revision = st.session_state.get('editor_revision',0) + 1
                st.success(f'Loaded {len(loaded)} scenarios')
            except Exception as exc:
                st.error(f'Import rejected: {exc}')
    if st.button('↺ Reset to synthetic sample', use_container_width=True):
        st.session_state.register = orig.copy()
        st.session_state.last_upload = None
        st.session_state.upload_revision = st.session_state.get('upload_revision',0) + 1
        st.session_state.editor_revision = st.session_state.get('editor_revision',0) + 1
        st.rerun()
    st.divider()
    st.caption('MODEL DISCLOSURE')
    st.warning('100% synthetic organization and data. This model is illustrative, not certified, calibrated, or an audit opinion.', icon='⚠️')

try:
    raw = validate_register(st.session_state.register)
    assessed = calculate_register(raw)
except Exception as exc:
    st.error(f'Risk register could not be assessed: {exc}')
    st.stop()

if page == 'Executive Command Center':
    heading('01 / Enterprise view','Executive Command Center','Prioritize material exposure, compare limits and identify the decisions requiring leadership attention.')
    c1,c2,c3,c4=st.columns(4)
    c1.metric('Inherent annualized loss',money(assessed.inherent_eal_usd.sum()))
    c2.metric('Residual annualized loss',money(assessed.residual_eal_usd.sum()),delta=money(assessed.residual_eal_usd.sum()-assessed.inherent_eal_usd.sum()),delta_color='inverse')
    c3.metric('Above scenario appetite',f'{int(assessed.exceeds_appetite.sum())} / {len(assessed)}')
    c4.metric('Modeled treatment opportunity',money(assessed.modeled_annual_benefit_usd.sum()))
    st.markdown('<div class="disclaimer">Annualized expected loss (EAL) is a synthetic model expectation, not a forecast or observed financial loss. Scenario totals assume additive exposures; shared dependencies may produce overlap.</div>',unsafe_allow_html=True)
    a,b=st.columns([1.25,1])
    with a:
        top=assessed.nlargest(8,'residual_eal_usd').sort_values('residual_eal_usd')
        fig=go.Figure(go.Bar(x=top.residual_eal_usd,y=top.risk_id+' · '+top.scenario.str.slice(0,42),orientation='h',marker_color='#2bd9b3'))
        fig.update_layout(title='Most material risk scenarios · residual EAL',xaxis_title='USD / year',height=455,margin=dict(l=6,r=8,t=50,b=30))
        st.plotly_chart(fig,use_container_width=True)
    with b:
        heat=np.zeros((5,5),dtype=int)
        for row in assessed.itertuples():
            heat[5-row.impact_1_5,row.likelihood_1_5-1]+=1
        fig=go.Figure(go.Heatmap(z=heat,x=[1,2,3,4,5],y=[5,4,3,2,1],colorscale='YlOrRd',text=heat,texttemplate='%{text}',hovertemplate='Likelihood %{x} / Impact %{y}: %{z} scenarios<extra></extra>'))
        fig.update_layout(title='Residual 5 × 5 qualitative heat map',xaxis_title='Likelihood score',yaxis_title='Severity score',height=455,margin=dict(l=6,r=5,t=50,b=30))
        st.plotly_chart(fig,use_container_width=True)
    grouped=assessed.groupby('business_service',as_index=False).agg(inherent=('inherent_eal_usd','sum'),residual=('residual_eal_usd','sum'),scenarios=('risk_id','size'))
    fig=go.Figure()
    fig.add_bar(name='Inherent',x=grouped.business_service,y=grouped.inherent,marker_color='#5f7d9a')
    fig.add_bar(name='Residual',x=grouped.business_service,y=grouped.residual,marker_color='#2bd9b3')
    fig.update_layout(title='Exposure by business service',barmode='group',yaxis_title='Synthetic annual EAL (USD)',height=350,margin=dict(l=6,r=5,t=45,b=50))
    st.plotly_chart(fig,use_container_width=True)
    st.subheader('Decisions requiring attention')
    flagged=assessed.loc[assessed.exceeds_appetite].sort_values('appetite_ratio',ascending=False)
    st.dataframe(flagged[['risk_id','scenario','owner','status','residual_eal_usd','appetite_eal_usd','appetite_ratio','due_date']].rename(columns={'residual_eal_usd':'Residual EAL (USD)','appetite_eal_usd':'Appetite (USD)','appetite_ratio':'Breach multiple'}),hide_index=True,use_container_width=True)

elif page == 'Risk Register':
    heading('02 / Risk register','Interactive Risk Register','Filter exposures and edit assessment assumptions; download the modified source register for Git version control.')
    x,y,z=st.columns(3)
    services=x.multiselect('Business services',sorted(raw.business_service.unique()),default=sorted(raw.business_service.unique()))
    domains=y.multiselect('Risk domains',sorted(raw.risk_domain.unique()),default=sorted(raw.risk_domain.unique()))
    tiers=z.multiselect('Residual tiers',['Critical','High','Moderate','Low'],default=['Critical','High','Moderate','Low'])
    subset=assessed[assessed.business_service.isin(services)&assessed.risk_domain.isin(domains)&assessed.tier.isin(tiers)]
    st.dataframe(subset[['risk_id','scenario','business_service','owner','status','annual_frequency','mean_severity_usd','evidence_confidence','inherent_eal_usd','residual_eal_usd','score_1_25','tier','exceeds_appetite']],hide_index=True,use_container_width=True,height=380)
    st.caption('Below: edit core frequencies, impacts, confidence, control efficacy and investment assumptions. "Apply" updates the live session, not the committed Git files.')
    editable=['risk_id','scenario','business_service','owner','annual_frequency','mean_severity_usd','severity_sigma','preventive_effectiveness','responsive_effectiveness','evidence_confidence','target_preventive','target_responsive','annual_treatment_cost_usd','appetite_eal_usd','due_date']
    changed=st.data_editor(raw[editable],hide_index=True,use_container_width=True,num_rows='fixed',disabled=['risk_id'],key=f"risk_data_editor_{st.session_state.get('editor_revision',0)}",height=350)
    col1,col2=st.columns(2)
    with col1:
        if st.button('Apply assessment edits',type='primary',use_container_width=True):
            merged=raw.copy()
            for col in editable:
                if col != 'risk_id': merged[col]=changed[col].to_numpy()
            try:
                st.session_state.register=validate_register(merged)
                st.session_state.editor_revision = st.session_state.get('editor_revision',0) + 1
                st.success('Edits applied to this browser session. Export below to persist them.')
                st.rerun()
            except Exception as exc:
                st.error(f'Changes not applied: {exc}')
    with col2:
        st.download_button('Export editable register CSV',raw.to_csv(index=False).encode('utf-8'),file_name='gridbridge_risk_register.csv',mime='text/csv',use_container_width=True)
    st.info('For reproducible portfolio work, keep original sample data in Git and commit your revised CSV separately with an explanation of changed assumptions.')

elif page == 'Risk Investigation':
    heading('03 / Investigation workbench','Risk Investigation','Trace a risk statement to controls and evidence; test how uncertainty changes the decision.')
    labels={r.risk_id:f'{r.risk_id} · {r.scenario}' for r in raw.itertuples()}
    selection=st.selectbox('Investigate scenario',list(labels),format_func=lambda k:labels[k])
    risk=raw[raw.risk_id==selection].iloc[0]
    r=assessed[assessed.risk_id==selection].iloc[0]
    left,right=st.columns([1.1,1])
    with left:
        st.subheader('Structured risk statement')
        st.markdown(f'**Threat:** {risk.threat}')
        st.markdown(f'**Control weakness:** {risk.weakness}')
        st.markdown(f'**Business consequence:** {risk.business_impact}')
        st.markdown(f'**Accountable owner:** {risk.owner} · **Treatment:** {risk.treatment}')
        st.markdown(f'**Indicative CSF outcomes:** `{risk.csf_2_outcomes}`')
        st.caption(f'Control refs: {risk.control_ids} · Evidence refs: {risk.evidence_ids}')
    with right:
        a,b,c=st.columns(3)
        a.metric('Inherent EAL',money(r.inherent_eal_usd))
        b.metric('Residual EAL',money(r.residual_eal_usd))
        c.metric('Risk limit',money(r.appetite_eal_usd))
        if r.exceeds_appetite:
            st.error(f'Modeled exposure is {r.appetite_ratio:.1f}× the synthetic appetite for this scenario.')
        else:
            st.success('Modeled exposure falls within the defined synthetic appetite.')
    st.divider()
    st.subheader('Interactive control hypothesis')
    st.caption('Adjust the proposed control effectiveness and confidence. These are counterfactual assumptions—not measured security improvements.')
    a,b,c=st.columns(3)
    p=a.slider('Preventive efficacy',0.0,1.0,float(risk.preventive_effectiveness),.01)
    q=b.slider('Responsive efficacy',0.0,1.0,float(risk.responsive_effectiveness),.01)
    conf=c.slider('Evidence confidence',0.0,1.0,float(risk.evidence_confidence),.01)
    copy=raw[raw.risk_id==selection].copy()
    copy.loc[:,'preventive_effectiveness']=p
    copy.loc[:,'responsive_effectiveness']=q
    copy.loc[:,'evidence_confidence']=conf
    tested=calculate_register(copy).iloc[0]
    m1,m2,m3=st.columns(3)
    m1.metric('Hypothetical annual EAL',money(tested.residual_eal_usd))
    m2.metric('Difference vs baseline',money(tested.residual_eal_usd-r.residual_eal_usd),delta=money(tested.residual_eal_usd-r.residual_eal_usd),delta_color='inverse')
    m3.metric('Appetite breach?', 'YES' if tested.exceeds_appetite else 'NO')
    chart=go.Figure(go.Bar(x=['Inherent','Current residual','Hypothetical residual','Defined appetite'],y=[r.inherent_eal_usd,r.residual_eal_usd,tested.residual_eal_usd,r.appetite_eal_usd],marker_color=['#63748d','#2bd9b3','#76b8ee','#f0b85d']))
    chart.update_layout(yaxis_title='USD/year',height=300,margin=dict(l=5,r=5,t=10,b=20))
    st.plotly_chart(chart,use_container_width=True)
    st.markdown('**Assurance interpretation:** evidence confidence is a manually assigned discount factor for simulated controls. Real assessments require population definition, independent sampling, testing, and traceable artifacts. A control description alone is not proof of operation.')

elif page == 'Monte Carlo Stress Lab':
    heading('04 / Quantitative stress test','Monte Carlo Stress Lab','Simulate annual loss distributions, severe tail outcomes, common threat shocks, and remediation portfolios.')
    a,b,c=st.columns(3)
    years=a.slider('Simulated years',1000,30000,10000,1000)
    shock=b.slider('Shared annual threat volatility',0.0,1.2,.35,.05,help='A common multiplicative frequency shock. This is a sensitivity parameter, not empirical correlation calibration.')
    seed=c.number_input('Random seed',min_value=0,max_value=999999,value=42,step=1)
    simulate_targets=st.checkbox('Compare proposed controls to current residual posture',value=True)
    payload=raw.to_json(orient='split')
    with st.spinner('Simulating annual events and severity...'):
        now=simulate_cached(payload,years,int(seed),shock,False)
        target=simulate_cached(payload,years,int(seed),shock,True) if simulate_targets else None
    m1,m2,m3,m4=st.columns(4)
    m1.metric('Modeled mean annual loss',money(now['mean']))
    m2.metric('95th percentile annual loss',money(now['p95']))
    m3.metric('99th percentile annual loss',money(now['p99']))
    m4.metric('Prob. zero annual loss',f'{now["prob_no_loss"]:.1%}')
    fig=go.Figure()
    fig.add_trace(go.Histogram(x=now['annual_losses'],name='Current residual',opacity=.70,marker_color='#2bd9b3',histnorm='probability',nbinsx=55))
    if target:
        fig.add_trace(go.Histogram(x=target['annual_losses'],name='Proposed controls',opacity=.58,marker_color='#75b7ed',histnorm='probability',nbinsx=55))
    fig.update_layout(barmode='overlay',title='Simulated distribution of annual portfolio loss',xaxis_title='Annual loss (USD)',yaxis_title='Proportion of simulated years',height=415,margin=dict(l=5,r=5,t=50,b=35))
    st.plotly_chart(fig,use_container_width=True)
    if target:
        x,y,z=st.columns(3)
        x.metric('Proposed mean annual loss',money(target['mean']))
        y.metric('Simulated mean reduction',money(now['mean']-target['mean']))
        z.metric('Annual proposed control cost',money(assessed.annual_treatment_cost_usd.sum()))
        st.caption('Risk reduction is modeled using target efficacy values and current evidence-confidence assumptions. Target values are proposals, not verified deployments.')
    st.subheader('Uncertainty and limitations')
    st.markdown('The model uses Poisson event counts, lognormal single-event severity and a shared annual frequency shock. These assumptions are deliberately visible. A 95th percentile is a simulated stress statistic, **not a guarantee**. Overlapping losses, cross-risk event coupling, changing exposures, legal costs and model error may be underestimated. Inputs are fictional and not empirically calibrated.')

elif page == 'Control Assurance':
    heading('05 / Control assurance','Control-to-Evidence Traceability','Inspect which controls map to documented sample artifacts and identify gaps before making assurance claims.')
    mapping=validate_mappings(raw,controls,evidence)
    a,b,c=st.columns(3)
    a.metric('Defined controls',len(controls))
    b.metric('Illustrative evidence records',len(evidence))
    c.metric('Risk mappings complete',f'{int(mapping.mapping_complete.sum())}/{len(mapping)}')
    domain_choice=st.multiselect('Control domains',sorted(controls.domain.unique()),default=sorted(controls.domain.unique()))
    selected=controls[controls.domain.isin(domain_choice)].merge(evidence,on='control_id',how='left',suffixes=('_control','_evidence'))
    st.dataframe(selected[['control_id','control_name','control_type','indicative_csf_2_outcome','evidence_id','sample_status','custodian','artifact_path']],hide_index=True,use_container_width=True,height=450)
    st.subheader('Data integrity review')
    st.dataframe(mapping,hide_index=True,use_container_width=True)
    if not mapping.mapping_complete.all():
        st.error('Some risk references do not resolve to a known control/evidence record.')
    else:
        st.success('All synthetic risk IDs resolve to defined control and evidence records. This checks references, not actual operating effectiveness.')
    st.info('Browse docs/evidence_samples/ for fictional evidence-request templates. Each explicitly disclaims independent verification. The control-to-CSF crosswalk is indicative; assess applicability and exact subcategory meaning before use in a real program.')

else:
    heading('06 / Reproducible methods','Methods & Exports','Audit the assumptions and export machine-readable results to reuse in other GRC projects.')
    st.subheader('Explicit mathematical design')
    st.latex(r'\mathrm{Inherent\ EAL}_i = \lambda_i \times \bar{L}_i')
    st.latex(r'\lambda_{res,i}=\lambda_i(1-e_{prev,i}\,c_i)')
    st.latex(r'\bar{L}_{res,i}=\bar{L}_i(1-e_{resp,i}\,c_i)')
    st.latex(r'\mathrm{Residual\ EAL}_i=\lambda_{res,i}\bar{L}_{res,i}')
    st.markdown('Here, $\\lambda$ is the assumed mean annual event count, $\\bar{L}$ is assumed mean event severity, $e$ is estimated control effectiveness (0–1), and $c$ is a subjective evidence-confidence factor (0–1). These are **local modeling choices** and are not provided as formulas by NIST.')
    st.markdown('**Model governance:** maintain a change log of estimates, rationale and owners; document whether inputs came from loss records, threat intelligence, expert elicitation or pure assumption. Do not substitute an assigned confidence score for empirical control testing.')
    st.subheader('Download current artifacts')
    a,b,c=st.columns(3)
    a.download_button('Risk assessment CSV',raw.to_csv(index=False).encode('utf-8'),'risk_assessment.csv','text/csv',use_container_width=True)
    b.download_button('Computed metrics CSV',assessed.to_csv(index=False).encode('utf-8'),'risk_metrics.csv','text/csv',use_container_width=True)
    c.download_button('Control mapping CSV',validate_mappings(raw,controls,evidence).to_csv(index=False).encode('utf-8'),'control_mapping_review.csv','text/csv',use_container_width=True)
    st.markdown('See `docs/METHODOLOGY.md`, `docs/THREAT_MODEL.md`, and `docs/CASE_STUDY.md` in this repository for the analytical narrative and limitations. Run `python -m gridbridge.report` to create a Git-trackable management brief.')

st.divider()
st.caption('GridBridge Energy Analytics · GRC Engineering Portfolio Lab · Synthetic case study · Not a real company, security audit, or assurance opinion')
