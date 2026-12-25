"""Predefined first-event endpoint, secondary engineering outcomes and matching checks."""
from pathlib import Path
import json,sys
import numpy as np,pandas as pd
from scipy.stats import t
out=Path('analysis');out.mkdir(exist_ok=True)
plan=pd.concat([pd.read_csv('plan.csv'),pd.read_csv('power.csv'),pd.read_csv('edge.csv')])
results=[];checks=[];ev=[]
def pct(x):return 100*np.mean(x) if len(x) else np.nan
def air(f):
    stop=1200000000; total=0
    for a,d in zip(f.time_ns,f.duration_ns):
        end=min(a+d,1920000000)
        total+=max(0,end-max(a,stop));stop=max(stop,end)
    return total/1e6
def reconstruct(p,n,v):
    gen=np.rint(p.gen_s.values*1000).astype(int)
    rx=p.rx_s.values*1000
    sta=p.sta.values
    g=np.full((821,32),-1,int)
    valid=(gen>=1100)&(rx>=0)&(rx<=1920)
    for shift in range(0,32,n):
        np.maximum.at(g,(np.ceil(rx[valid]-1e-8).astype(int)-1100,(sta[valid]+shift)%32),gen[valid])
    g=np.maximum.accumulate(g,axis=0)
    y=v[np.maximum(0,(g-1100)//5),np.arange(32)]
    y[g<0]=np.nan
    return g,y
for r in plan.itertuples(index=False):
    if 'partial' in sys.argv and not all(Path(f'raw/{r.name}_{a}_summary.json').is_file() for a in 'AWN'):continue
    trace=pd.read_csv(r.trace)
    v=pd.read_csv(f'inputs/grid{r.i}.csv').v.values.reshape(-1,32)
    truth=v[np.arange(821)//5]
    start=np.flatnonzero((truth!=truth[0]).any(axis=1))[0]
    assert start in range(90,111,5)
    case='pv' if r.i<10 else 'load'
    key=dict(r._asdict(),first=case,offset=start-100)
    ctrl={};grant={};ident={};selections={}
    for arm in 'AWN':
        root=f'raw/{r.name}_{arm}_'
        p=pd.read_csv(root+'packets.csv');f=pd.read_csv(root+'phy.csv')
        e=pd.read_csv(root+'events.csv',dtype=str)
        s=json.loads(Path(root+'summary.json').read_text())
        assert s['seed']==r.seed and s['arm']==arm and s['scheduler']==r.rule and s['timing']==r.timing
        assert s['associated_at_t0']==s['blockack_at_t0']==r.n and s['selected_time_s']>=1.2
        assert (p.send_bytes==r.payload).all() and (p.id==trace.id).all() and (p.gen_s==trace.time_s).all() and (p.sta==trace.sta).all()
        assert ((p.rx_s<0)|(p.rx_s>=p.gen_s)).all()
        ident[arm]=p.initial.tolist()
        rep=e[(e.event=='report')&(e.selected_or_users=='1')]
        selections[arm]=s['selected_time_s']
        if arm!='N':
            h=e[e.event=='preinfo_hash'].time_or_hash.tolist()
            assert len(h)==1 and len(rep)==s['selected_reports']
            assert s['masked']==(len(rep) if arm=='W' else 0)
            ctrl[arm]=(h,rep.iloc[:,1:6].values.tolist())
        grant[arm]=f.loc[(f.basic==1)&(f.time_ns>=1200000000),['time_ns','users']].values.tolist()
        initial=(p.deadline_s>1.2)&(p.gen_s<1.2)&((p.rx_s<0)|(p.rx_s>1.2));later=(p.gen_s>=1.2)&(p.gen_s<1.84)
        on=(p.rx_s>=0)&(p.rx_s<=p.deadline_s)
        g,y=reconstruct(p,r.n,v)
        age=np.arange(1100,1921)[:,None]-g
        z=dict(**key,arm=arm,exchange_ms=1000*selections[arm],decoded=s['selected_reports'],boundary_corrections=int(sum(initial!=(p.initial==1))),initial_n=sum(initial),later_n=sum(later),
               initial_pct=pct(on[initial]),later_pct=pct(on[later]),combined_pct=pct(on[initial|later]),
               tx_ms=air(f),report_ms=air(f[f.report==1]),basic_n=len(grant[arm]))
        for name,j in [('first',start),('second',450),('full',100)]:
            w=slice(j,j+80 if name!='full' else 740)
            for d in [20,40,80,100]:
                z[f'{name}_fresh{d}']=pct((g[w]>=0)&(age[w]<=d))
            z[name+'_missing']=pct(g[w]<0)
            z[name+'_age']=np.mean(age[w][g[w]>=0])
            z[name+'_rmse_mpu']=1000*np.sqrt(np.nanmean((truth[w]-y[w])**2))
            if name=='full':continue
            hits=[];pre=[];delay=[]
            for b in np.flatnonzero(truth[j]<.95):
                low=np.arange(j,j+150)
                assert (truth[low,b]<.95).all() and truth[j-1,b]>=.95
                det=low[y[low,b]<.95]
                d=det[0]-j if len(det) else np.inf
                hits.append(d<=80);pre.append(1100+j+d<z['exchange_ms']);delay.append(min(150,d))
                ev.append(dict(name=r.name,arm=arm,event=name,bus=b+1,delay_ms=d,within80=int(d<=80),pre=int(pre[-1])))
            z[name+'_events']=len(hits);z[name+'_det80']=pct(hits);z[name+'_pre']=pct(pre)
            z[name+'_delay_capped']=np.mean(delay) if hits else np.nan
        results.append(z)
    assert ctrl['A']==ctrl['W'] and ident['A']==ident['W']==ident['N'] and len(set(selections.values()))==1,r.name
    checks.append(dict(name=r.name,matched=True,decoded=len(ctrl['A'][1]),changed_grants=grant['A']!=grant['W']))
df=pd.DataFrame(results);ck=pd.DataFrame(checks)
if 'partial' not in sys.argv:assert len(df)==480 and len(ck)==160
df.to_csv(out/'runs.csv',index=False);ck.to_csv(out/'checks.csv',index=False)
pd.DataFrame(ev).to_csv(out/'events.csv',index=False)
keys=['group','rule','timing']
metrics=df.columns[df.columns.get_loc('exchange_ms'):].tolist()
df.groupby(keys+['arm'])[metrics].mean().to_csv(out/'means.csv')
diff=[];effects=[]
for k,z in df.groupby(keys):
    a=z[z.arm=='A'].set_index('i')[metrics]
    for c in 'WN':
        d=a-z[z.arm==c].set_index('i')[metrics]
        diff.append(d.reset_index().assign(group=k[0],rule=k[1],timing=k[2],contrast='A-'+c))
        for m in metrics:
            v=d[m].dropna();n=len(v)
            if n<2:continue
            primary=k[0]=='core' and c=='W' and m=='first_fresh40'
            h=t.ppf(1-.025/(4 if primary else 1),n-1)*v.sem()
            effects.append([*k,'A-'+c,m,primary,n,v.mean(),v.mean()-h,v.mean()+h,(v>0).sum(),(v<0).sum()])
pd.concat(diff).to_csv(out/'paired.csv',index=False)
ef=pd.DataFrame(effects,columns=keys+['contrast','metric','primary','n','mean','lower','upper','positive','negative'])
ef.to_csv(out/'effects.csv',index=False)
print(ck.shape[0], 'matched, changed grant sequences',ck.changed_grants.sum(),'empty',sum(ck.decoded==0))
print(ef[ef.primary].to_string(index=False))
