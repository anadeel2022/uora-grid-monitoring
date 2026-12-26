"""Paired comparisons with prerecording in Protocol.md. Units are per profile."""
import numpy as np,pandas as pd
from scipy.stats import t
from pathlib import Path
import sys
from run import rules
D=Path('analysis')
m=pd.read_csv(D/'runs.csv');assert len(m)==912
assert m.duplicated(['case','seed','rule','arm']).sum()==0
measures='weighted delay maxdelay det80 complete80 missed150 stale stale_depth missing fresh40 fresh20 fresh80 rmse delivery report_ms exclusive_ms tx_ms polls decoded'.split()
main=m[m.arm=='A']
m.groupby(['case','rule','arm'])[measures].mean().to_csv(D/'means.csv')
for f in ['event','profile']:
    main.groupby(['case',f,'rule'])[measures].mean().to_csv(D/(f+'_means.csv'))
def set_of(case,r,a):
    data=m[(m['case']==case)&(m.rule==r)&(m.arm==a)].sort_values('seed').set_index('seed')
    assert len(data)==24 and data.groupby(['profile','event']).size().eq(6).all()
    return data
def allsigns(x):
    v=np.array([0.])
    for scalar in x:v=np.r_[v-scalar,v+scalar]
    return v
def exact_symmetry(x):
    # Enumerate 2^24 signs in two groups. The two tails are symmetric.
    threshold=abs(x.sum())-1e-10
    if threshold<=0:return 1.
    l=allsigns(x[:12]);r=np.sort(allsigns(x[12:]))
    sizes=len(r)-np.searchsorted(r,threshold-l,'left')
    return min(1.,2.*sizes.sum()/(len(r)*len(l)))
def power_pair(x,y,d,metric,adj):
    h=t.ppf(1-.025/adj,23)*d.std(ddof=1)/np.sqrt(24)
    tol=1e-10
    if d.std(ddof=1)<1e-13:h=np.nan
    out=dict(left_mean=x[metric].mean(),right_mean=y[metric].mean(),mean=d.mean(),lo=d.mean()-h,hi=d.mean()+h,
             lower=int((d<-tol).sum()),higher=int((d>tol).sum()),tie=int((abs(d)<=tol).sum()),family=adj)
    if metric=='weighted':
        v=np.array([d.loc[k.index].var(ddof=1)/(6*16) for _,k in x.groupby(['event','profile'])])
        df=5*v.sum()**2/(v@v) if v.sum()>0 else np.nan
        hw=t.ppf(1-.025/adj,df)*np.sqrt(v.sum())
        out.update(strat_df=df,strat_lo=d.mean()-hw,strat_hi=d.mean()+hw,
                   flip=exact_symmetry(d.to_numpy()),loo_lo=((d.sum()-d)/23).min(),loo_hi=((d.sum()-d)/23).max())
    return out
rows=[];diff=[];explore=[]
for case in ['bw','lv']:
    other=[(r,'A') for r in rules if r!='grid']
    specs=[('policy','grid',r,a,24) for r,a in other]
    specs += [('report',r,r,'W',8) for r in ['rr','backlog','age','grid']]
    specs += [('skip',r,r,'N',1) for r in ['grid','rr']]
    for group,left,right,arm,N in specs:
        x=set_of(case,left,'A');y=set_of(case,right,arm)
        assert x.index.equals(y.index)
        k=dict(case=case,test=group,left=left,right=right,control=arm)
        d=x[measures]-y[measures]
        diff.append(d.assign(**k))
        for metric in measures:
            rows.append(dict(**k,metric=metric,**power_pair(x,y,d[metric],metric,N if metric=='weighted' else 1)))
        for kind in ['event','profile']:
            for val,xs in x.groupby(kind):
                q=d.loc[xs.index,'weighted']
                hw=q.sem()*t.ppf(.975,11) if q.std()>1e-13 else np.nan
                explore.append(dict(**k,by=kind,level=val,n=len(q),mean=q.mean(),low=q.mean()-hw,high=q.mean()+hw))
out=pd.DataFrame(rows)
for group,size in [('policy',24),('report',8)]:
    q=out[(out.test==group)&(out.metric=='weighted')].sort_values('flip')
    assert len(q)==size
    out.loc[q.index,'flip_holm']=np.minimum(1.,np.maximum.accumulate(q.flip.to_numpy()*np.arange(size,0,-1)))
out.to_csv(D/'effects.csv',index=False)
primary=out[(out.test=='policy')&(out.metric=='weighted')]
primary.to_csv(D/'policy_primary.csv',index=False)
out[(out.test=='report')&(out.metric=='weighted')].to_csv(D/'report_family.csv',index=False)
pd.concat(diff).to_csv(D/'differences.csv')
pd.DataFrame(explore).to_csv(D/'subsets.csv',index=False)
print(primary[['case','right','left_mean','right_mean','mean','lo','hi','strat_lo','strat_hi','flip_holm','lower']].round(4).to_string(index=False))
print('Verified 24 policy contrasts, 8 A-W contrasts, 4 exploratory A-N contrasts.')
