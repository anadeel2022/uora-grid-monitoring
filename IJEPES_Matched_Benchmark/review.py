"""Reconstruct historical estimates and additional paired comparisons from seed tables."""
import numpy as np,pandas as pd
from scipy.stats import t
from pathlib import Path
out=Path('analysis')
def interval(d,m):
    assert len(d)==20 and d.notna().all() and d.index.is_unique
    mean=d.mean()
    h=t.ppf(1-.025/m,19)*d.sem()
    return mean,mean-h,mean+h
orig=pd.read_csv('previous/paired_seed_effects.csv')
ref=pd.read_csv('previous/effect_summary.csv')
ref=ref[ref.cohort.isin(['initial','later','all'])]
for r in ref.itertuples():
    z=orig[(orig.scheduler==r.scheduler)&(orig.family==r.family)&(orig.timing==r.timing)&(orig.cohort==r.cohort)].set_index('seed')
    assert np.allclose(interval(100*(z.A-z.W),24),[r.mean_pp,r.low_simultaneous_pp,r.high_simultaneous_pp])
assert len(ref)==24
v=pd.read_csv('previous/v2/runs.csv')
v=v[v.group=='core']
e=pd.read_csv('previous/v2/effects.csv')
e=e[e.primary]
for r in e.itertuples():
    z=v[(v.rule==r.rule)&(v.timing==r.timing)].pivot(index='seed',columns='arm',values='first_fresh40')
    assert np.allclose(interval(z.A-z.W,4),[r.mean,r.lower,r.upper])
print('Passed 24 archived and 4 V2 simultaneous interval checks.')
d=pd.read_csv(out/'runs.csv')
assert len(d)==300 and d['seed'].nunique()==20
for key in ['rr','backlog']:
    a=v[(v.rule==key)&(v.timing=='immediate')].sort_values(['seed','arm'])
    b=d[d.rule==key].sort_values(['seed','arm'])
    c=['first_fresh40','first_rmse_mpu','combined_pct','report_ms','first_det80']
    assert np.allclose(a[c],b[c])
print('All five measures for reused immediate V2 rows match the archived analysis.')
acq=d[d.arm=='A']
metrics=['first_fresh20','first_fresh40','first_fresh80','first_fresh100','first_age','first_rmse_mpu','first_det80','first_delay_capped','combined_pct','report_ms','tx_ms','full_fresh40']
rows=[]
for metric in metrics:
    z=acq.pivot(index='seed',columns='rule',values=metric)
    for r in ['rr','backlog']:
        for other in ['sa','ra5','discovery']:
            delta=z[r]-z[other]
            m=6 if metric=='first_fresh40' else 1
            rows.append([metric,r,other,m,*interval(delta,m),(delta>0).sum(),(delta<0).sum()])
h=pd.DataFrame(rows,columns='metric left right family mean lower upper positive negative'.split())
h.to_csv(out/'between_rules.csv',index=False)
print(h[h.family==6].round(4).to_string(index=False))
a=acq.groupby('rule')[metrics].mean()
a.to_csv(out/'acquired.csv')
print(a.round(3).to_string())
p=d.pivot(index='seed',columns=['rule','arm'],values='first_fresh40')
effects={r:p[r,'A']-p[r,'W'] for r in d.rule.unique()}
print('Exploratory direct difference in information benefits (backlog minus credit RR), 95% pointwise',interval(effects['backlog']-effects['rr'],1))
for rule,g in acq.groupby('rule'):
    assert g.seed.nunique()==20 and len(g)==20
    print(rule,'pre-event detection share',g.first_pre.mean(),'minimum on-time',g.combined_pct.min())
