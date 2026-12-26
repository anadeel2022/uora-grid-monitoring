"""Independent arithmetic on earlier outputs. Inputs 'context' are frozen extracts."""
from pathlib import Path
import pandas as pd, numpy as np
from scipy.stats import t
out=Path('analysis');out.mkdir(exist_ok=True)
def read(n):return pd.read_csv(f'context/{n}.csv')
def ci(x,m=1):
    assert len(x)==20 and x.notna().all()
    h=t.ppf(1-.025/m,19)*x.sem()
    return [x.mean(),x.mean()-h,x.mean()+h]
p=read('cohort_outcomes')
assert len(p)==2400 and (p.timely+p.failed==p.offered).all()
k=['scheduler','family','timing','seed','arm']
g=p.pivot(index=k,columns='cohort',values=['offered','timely','failed'])
for m in ['offered','timely','failed']:
    assert (g[m]['initial']+g[m]['early']+g[m]['late']==g[m]['all']).all()
    assert (g[m]['early']+g[m]['late']==g[m]['later']).all()
assert len(g)==480
sm=read('effect_summary')
v=read('runs')
bv=read('benchmark_runs')
assert len(v)==480 and len(bv)==300
assert (v.group=='core').sum()==240
grid=read('core');between=read('between_rules')
a=p.pivot(index=k[:-1]+['cohort'],columns='arm',values='ratio')*100
ar=pd.read_csv('reference/runs.csv')
fo=[]
for r in sm.query("cohort in ('initial','later','all')").itertuples():
    z=a.xs((r.scheduler,r.family,r.timing,r.cohort),level=['scheduler','family','timing','cohort'])
    d=z.A-z.W
    assert np.allclose(ci(d,24),[r.mean_pp,r.low_simultaneous_pp,r.high_simultaneous_pp],atol=1e-9,rtol=0.)
    if r.timing=='immediate':
        ref=ar[(ar.case==r.family+'2')&(ar.rule==r.scheduler)].pivot(index='seed',columns='arm',values='combined' if r.cohort=='all' else r.cohort)
        assert np.allclose(ref[['A','W']],z[['A','W']],rtol=0,atol=1e-9)
    fo.append(['packet',r.scheduler,r.family,r.timing,r.cohort,24,z.A.mean(),z.W.mean(),*ci(d,24)])
vv=v[v.group=='core']
for r in grid.query("group=='core' and contrast=='A-W' and metric=='first_fresh40'").itertuples():
    z=vv[(vv.rule==r.rule)&(vv.timing==r.timing)].pivot(index='seed',columns='arm',values=r.metric)
    d=z.A-z.W
    assert np.allclose(ci(d,4),[r.mean,r.lower,r.upper],rtol=0,atol=1e-9)
    if r.timing=='immediate':
        ref=ar[(ar.case=='core')&(ar.rule==r.rule)].pivot(index='seed',columns='arm',values='fresh40')
        assert np.allclose(ref[['A','W']],z[['A','W']],rtol=0,atol=1e-9)
        for arm in 'AWN':
            w=bv[(bv.rule==r.rule)&(bv.arm==arm)].sort_values('seed')
            assert np.array_equal(w.first_fresh40.values,z[arm].values)
    fo.append(['feeder',r.rule,'core',r.timing,'fresh40',4,z.A.mean(),z.W.mean(),*ci(d,4)])
z=bv.query("arm=='A'").pivot(index='seed',columns='rule',values='first_fresh40')
for r in between.query("metric=='first_fresh40'").itertuples():
    d=z[r.left]-z[r.right]
    assert np.allclose(ci(d,6),[r.mean,r.lower,r.upper],rtol=0,atol=1e-9)
    fo.append(['policy',r.left,r.right,'immediate','fresh40',6,z[r.left].mean(),z[r.right].mean(),*ci(d,6)])
assert len(fo)==34
pd.DataFrame(fo,columns='source left_rule family_or_right_rule timing outcome family_size left right effect low high'.split()).to_csv(out/'earlier_checks.csv',index=False)
def traffic(dat,radius):
    q=dat[dat['case'].isin(['onoff','burst','onoff2','burst2'])].copy()
    q['family']=q.case.str.replace('2','')
    for rule,u in q.groupby('rule'):
        z=u.pivot(index='seed',columns=['family','arm'],values='initial')
        on=z.onoff.A-z.onoff.W
        burst=z.burst.A-z.burst.W
        yield [rule,radius,on.mean(),burst.mean(),*ci(on-burst)]
if (out/'runs.csv').exists():
    extra=pd.read_csv(out/'runs.csv')
    t1=list(traffic(ar,2))+list(traffic(extra,20))
    tab=pd.DataFrame(t1,columns='rule radius_m onoff burst contrast low high'.split())
    tab.to_csv(out/'traffic_exploratory.csv',index=False);print(tab.round(3))
    print('New sensitivity branches',len(extra))
print('Matched all 24 packet, 4 feeder and 6 policy contrasts to earlier estimates.')

# Check the separately adjusted three new A-minus-W configurations.
be=read('benchmark_effects');chk=[]
for rule in ['sa','ra5','discovery']:
    y=bv[bv.rule==rule].pivot(index='seed',columns='arm',values='first_fresh40')
    row=be[(be.rule==rule)&(be.metric=='first_fresh40')&(be.contrast=='A-W')].iloc[0]
    assert np.allclose(ci(y.A-y.W,3),[row['mean'],row.lower,row.upper],rtol=0,atol=1e-9)
    chk.append([rule,y.A.mean(),y.W.mean(),*ci(y.A-y.W,3)])
pd.DataFrame(chk,columns='rule A W effect low high'.split()).to_csv(out/'comparator_checks.csv',index=False)
print('Also verified the separate 3 within-comparator contrasts.')
