"""Exploratory contrasts chosen after the main experiment. Read cross/Design.md before use."""
from pathlib import Path
import pandas as pd,numpy as np,json
from scipy.stats import t
from cross_run import new
from measure import assess
out=Path('cross/analysis')
assert new==json.loads(Path('cross/jobs.json').read_text())
meta=pd.read_csv('profiles.csv').to_dict('records')
metrics=['weighted','delay','maxdelay','det80','complete80','stale','fresh40','delivery','report_ms','exclusive_ms','tx_ms']
allrows=[];buses=[]
for i,j in enumerate(new):
    z,d=assess(meta[i//4],j,buses,[])
    assert z['rule']==j['scheduler'] and z['arm']=='A' and z['seed']==j['seed']
    allrows.append(z)
extra=pd.DataFrame(allrows)
extra.to_csv(out/'new_runs.csv',index=False);pd.DataFrame(buses).to_csv(out/'new_buses.csv',index=False)
m=pd.read_csv('analysis/runs.csv')
base=m.query("arm=='A' and rule in ['grid','rr','cucb']")
combined=pd.concat([base,extra],ignore_index=True)
assert len(combined)==336 and combined.groupby('seed').rule.nunique().eq(7).all()
assert combined.groupby('seed').offered.nunique().eq(1).all() and combined.groupby('seed').bytes.nunique().eq(1).all()
combined.groupby(['case','rule'])[metrics].mean().to_csv(out/'means.csv')
specs=[('grant','grantw','rr'),('grant','grid','pollw'),('grant','mixw','mixc'),
       ('poll','pollw','rr'),('poll','grid','grantw'),('poll','pollw','mixc'),('poll','grid','mixw'),
       ('both','grid','mixc'),('split','mixc','cucb')]
stats=[];diff=[]
for c in ['bw','lv']:
    x=combined[combined.case==c].set_index(['rule','seed']).sort_index()
    for stage,a,b in specs:
        l=x.loc[a];r=x.loc[b]
        assert l.index.equals(r.index) and len(l)==24
        k=dict(case=c,stage=stage,left=a,right=b)
        delta=l[metrics]-r[metrics];diff.append(delta.assign(**k))
        for metric in metrics:
            q=delta[metric];h=t.ppf(1-.025/18,23)*q.sem() if metric=='weighted' and q.std()>1e-12 else np.nan
            stats.append(dict(**k,metric=metric,left_mean=l[metric].mean(),right_mean=r[metric].mean(),mean=q.mean(),
                lo=q.mean()-h,hi=q.mean()+h,lower=int((q<-1e-9).sum()),higher=int((q>1e-9).sum())))
stats=pd.DataFrame(stats)
pd.concat(diff).to_csv(out/'differences.csv')
stats.to_csv(out/'effects.csv',index=False)
main=stats.query("metric=='weighted'")
assert len(main)==18
print(main[['case','stage','left','right','mean','lo','hi','lower','higher']].round(3).to_string(index=False))
print('192 additional branches validated, 18 exploratory paired contrasts, 48 reused profiles.')

