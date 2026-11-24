"""Generate deterministic machine-readable and Markdown executive risk reports."""
import argparse
import json
from pathlib import Path
import pandas as pd
from .engine import calculate_register,validate_mappings

ROOT=Path(__file__).resolve().parents[1]

def generate(data_path:Path, out:Path)->Path:
    f=calculate_register(pd.read_csv(data_path))
    top=f.sort_values('residual_eal_usd',ascending=False).head(6)
    breaches=f[f.exceeds_appetite]
    rows=['# GridBridge · Synthetic Cyber Risk Decision Brief','','**Case study — not real audit evidence or calibrated loss estimates.**','',
          '## Executive view','',
          f'- Documented scenarios: **{len(f)}**',
          f'- Inherent model EAL: **${f.inherent_eal_usd.sum():,.0f}/year**',
          f'- Residual model EAL: **${f.residual_eal_usd.sum():,.0f}/year**',
          f'- Scenarios above assigned appetite: **{len(breaches)}**',
          f'- Modeled annual gross opportunity from proposed treatments: **${f.modeled_annual_benefit_usd.sum():,.0f}**',
          f'- Proposed annualized treatment expenditure: **${f.annual_treatment_cost_usd.sum():,.0f}**','',
          '## Priority scenarios','',
          '| ID | Scenario | Owner | Residual expected loss / year | Appetite ratio |','|---|---|---|---:|---:|']
    for row in top.itertuples():
        rows.append(f'| {row.risk_id} | {row.scenario.replace("|","/")} | {row.owner} | ${row.residual_eal_usd:,.0f} | {row.appetite_ratio:.1f}× |')
    rows+=['','## Leadership decision requirements','',
           '1. Confirm annual loss scenario definitions and risk appetite with accountable business owners.',
           '2. Demand current, time-stamped source evidence for every claimed control; sample and test operation.',
           '3. Review top appetite breaches and agree on a treatment owner, approval path, expected completion date, and retest plan.',
           '4. Challenge dependencies, risk overlap, severity tails, and modeled control effectiveness before financial use.','',
           '## Scope and caveats','',
           'Fictional energy analytics company, synthetic values, non-calibrated loss model. NIST guidance informs process, not the formula. This brief is for training and portfolio demonstration.','']
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text('\n'.join(rows),encoding='utf-8')
    meta={'scenario_count':len(f),'inherent_eal_usd':float(f.inherent_eal_usd.sum()),'residual_eal_usd':float(f.residual_eal_usd.sum()),'appetite_breach_count':len(breaches),'gross_treatment_benefit_usd':float(f.modeled_annual_benefit_usd.sum()),'annual_treatment_cost_usd':float(f.annual_treatment_cost_usd.sum()),'synthetic':True}
    out.with_suffix('.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser(description='Produce synthetic executive risk brief from a CSV register.')
    p.add_argument('--data',type=Path,default=ROOT/'data'/'risks.csv')
    p.add_argument('--out',type=Path,default=ROOT/'outputs'/'executive_brief.md')
    args=p.parse_args()
    print('Wrote',generate(args.data,args.out))
