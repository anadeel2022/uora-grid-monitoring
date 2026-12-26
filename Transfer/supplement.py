"""Post-plan diagnostics. Decompose occupancy and compare all 13 applied settings in pairs."""
from pathlib import Path
import numpy as np, pandas as pd
from itertools import combinations
from scipy.stats import t
from run import rules
from measure import union
D=Path('analysis')
m=pd.read_csv(D/'runs.csv')
def timing(r):
    f=pd.read_csv(f'raw/{r.case}_{r.i}_{r.rule}_{r.arm}_phy.csv',keep_default_na=False)
    trigger=(f.node==r.n)&(f.report.eq(1)|f.basic.eq(1))
    stage=f.report.where(trigger).ffill()
    time=f.time_ns.where(trigger).ffill()
    end=(f.time_ns+f.duration_ns).where(trigger).ffill()
    reply=(f.node!=r.n)&(f.report==1)
    # QoS Nulls follow either a poll or a Basic TF. Check SIFS + propagation lag.
    lag=(f.time_ns-end).loc[reply]
    assert lag.between(16000,16100).all(),(r,lag.min(),lag.max())
    poll=(f.report==1)&(stage==1)
    basicnull=reply&(stage==0)
    assert (poll|basicnull).equals(f.report==1)
    pollms=union(f[poll]);basicms=union(f[basicnull])
    assert abs(r.report_ms-pollms-basicms)<1.e-6
    # An AP poll may overlap an ongoing data transmission on weak uplinks.
    # Compute the intersections explicitly instead of presuming disjointness.
    po=max(0.,pollms+union(f[f.report==0])-union(f[~basicnull]))
    bo=max(0.,basicms+union(f[f.report==0])-union(f[~poll]))
    assert abs(po+bo-(r.report_ms-r.exclusive_ms))<1.e-6
    if po<1.e-9:po=0.
    if bo<1.e-9:bo=0.
    return dict(case=r.case,i=r.i,seed=r.seed,rule=r.rule,arm=r.arm,bsrp_ms=pollms,basic_null_ms=basicms,
          bsrp_overlap_ms=po,basic_overlap_ms=bo,report_ms=r.report_ms,overlap_ms=r.report_ms-r.exclusive_ms,exclusive_ms=r.exclusive_ms,tx_ms=r.tx_ms)
times=pd.DataFrame(timing(r) for r in m.itertuples())
times.to_csv(D/'airtime.csv',index=False)
assert (times.seed==m.seed).all()
m['bsrp_ms']=times.bsrp_ms
m['basic_null_ms']=times.basic_null_ms
A=m[m.arm=='A']
metrics=['weighted','delay','maxdelay','fresh40','stale','delivery','complete80','det80','missing','rmse','bsrp_ms','basic_null_ms','report_ms','exclusive_ms','tx_ms','polls']
A.groupby(['case','rule'])[metrics].mean().to_csv(D/'operating.csv')
records=[]
for case in ['bw','lv']:
    q=A[A.case==case].set_index(['rule','seed']).sort_index()
    for a,b in combinations(rules,2):
        x=q.loc[a];y=q.loc[b]
        assert len(x)==len(y)==24 and x.index.equals(y.index)
        for metric in metrics:
            d=x[metric]-y[metric]
            mean=d.mean()
            se=d.sem() if d.std()>1e-12 else np.nan
            point=se*t.ppf(.975,23)
            sim=se*t.ppf(1-.025/156,23) if metric=='weighted' else np.nan
            records.append(dict(case=case,left=a,right=b,metric=metric,left_mean=x[metric].mean(),right_mean=y[metric].mean(),mean=mean,
              lo=mean-point,hi=mean+point,lo156=mean-sim,hi156=mean+sim))
allpairs=pd.DataFrame(records);allpairs.to_csv(D/'all_pairs.csv',index=False)
assert len(allpairs[allpairs.metric=='weighted'])==156
print('Reconciled QoS Null airtime for every run. Additional 156 policy differences for H are exploratory.')


# An all-bus indication deadline is different from the generation-to-reception packet deadline.
# The event is over at 150 ms, so the last definite observation is the 149-ms grid point.
out=[]
for (c,r),q in A.groupby(['case','rule']):
    for d in range(150):
        out.append(dict(case=c,rule=r,ms=d,all_detected=int(q.maxdelay.le(d).sum()),profiles=len(q)))
        if d==80:assert q.maxdelay.le(d).sum()==q.complete80.sum()/100
pd.DataFrame(out).to_csv(D/'deadline_sweep.csv',index=False)
# Keep the weighting sensitivity visible separately from ordinary unweighted times and tail risk.
df=pd.read_csv(D/'buses.csv');data=[]
for (c,s),q in df.query("arm=='A' and rule=='grid'").groupby(['case','seed']):
    i=q.i.iloc[0];maps=pd.read_csv('inputs/'+c+'_map.csv')
    y=pd.read_csv(f'inputs/{c}_{i}_v.csv')
    assert (y.sta==maps.sta).all()
    depth=np.maximum(0,.95-y.event)
    data.append(dict(case=c,seed=s,profile=q.profile.iloc[0],event=q.event.iloc[0],
      affected=len(q),rank_correlation=maps.weight.corr(depth,'spearman'),mean_depth=depth[depth>0].mean()))
pd.DataFrame(data).to_csv(D/'sensitivity_alignment.csv',index=False)

