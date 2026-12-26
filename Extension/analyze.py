"""Reconstruct the sensitivity data from packet IDs, PHY records and input voltages.
Run from this directory. --refresh uses the frozen raw subset in reference/raw/.
Do not use python -O, because all integrity checks run as assertions."""
from pathlib import Path
import sys, json, hashlib
import numpy as np
import pandas as pd
from scipy.stats import t
from run import plan
assert __debug__
out=Path('analysis'); out.mkdir(exist_ok=True)
ref=Path('reference'); ref.mkdir(exist_ok=True)
assert hashlib.sha256(Path('PLAN.md').read_bytes()).hexdigest()==Path('PLAN.sha256').read_text().split()[0]
jobs=json.loads(Path('plan.json').read_text())
assert jobs==plan()
prev={'onoff':'onoff2','burst':'burst2','mixed':'core','joint':'core','rings':'core','single':'core'}
def sig(x):return hashlib.sha256(x).hexdigest()
def voltages(p,i):
    data=pd.read_csv(f'inputs/grid{i}.csv')
    v=data.v.to_numpy().reshape(-1,32)
    tr=v[np.arange(821)//5]
    j=np.flatnonzero((tr!=tr[0]).any(axis=1))[0]
    assert j in range(90,111,5)
    g=np.rint(p.gen_s.to_numpy()*1000).astype(int);r=p.rx_s.to_numpy()*1000
    sel=(g>=1100)&(r>=0)&(r<=1920)
    newest=np.full((821,32),-1,int)
    np.maximum.at(newest,(np.ceil(r[sel]-1e-8).astype(int)-1100,p.sta.to_numpy()[sel]),g[sel])
    newest=np.maximum.accumulate(newest,axis=0)
    y=v[np.maximum(0,(newest-1100)//5),np.arange(32)]
    y[newest<0]=np.nan
    w=slice(j,j+80)
    age=np.arange(1100+j,1180+j)[:,None]-newest[w]
    fresh=(newest[w]>=0)&(age<=40)
    low=np.where(tr[j]<.95)[0]
    assert len(low)>0 and (tr[j-1,low]>=.95).all() and (tr[j:j+150,low]<.95).all()
    hits=(y[j:j+150,low]<.95)
    d=np.where(hits.any(axis=0),np.argmax(hits,axis=0),150)
    return dict(onset_ms=1100+j,affected=len(low),fresh40=100*fresh.mean(),weak40=100*fresh[:,(np.arange(32)+i)%4==3].mean(),
        missing=100*np.isnan(y[w]).mean(),rmse_pu=np.sqrt(np.nanmean((tr[w]-y[w])**2)),
        detection80=100*np.mean(d<=80),complete80=100*int(max(d)<=80),delay_ms=np.mean(d),
        censored150=int(sum(d==150)),last_ms=max(d),fresh_n=fresh.sum())
def evaluate(old,jobs=jobs):
    rows=[]; checks=[]
    for a,b in zip(jobs[::2],jobs[1::2]):
        assert a['arm']=='A' and b['arm']=='W'
        c=a['out'].split('/')[1].split('_')[0];i=a['scenarioIndex'];rule=a['scheduler'];seed=a['seed'];n=a['stations']
        pkt=n==60
        if old and c not in ('onoff','burst','mixed'):continue
        case=prev[c] if old else c
        fixed=dict(case=case,rule=rule,i=i,seed=seed)
        trace=pd.read_csv(a['trace'])
        ctrl=[];grant=[]
        for task in [a,b]:
            arm=task['arm']
            path=task['out']
            if old:
                path=f'reference/raw/{case}_{i}_{rule}_{arm}'
            def file(k):return Path(path+'_'+k)
            s=json.loads(file('summary.json').read_text())
            assert (s['seed'],s['scheduler'],s['arm'],s['timing'])==(seed,rule,arm,'immediate')
            assert s['associated_at_t0']==s['blockack_at_t0']==n and s['selected_time_s']>=1.2
            p=pd.read_csv(file('packets.csv'))
            assert p.id.is_unique and (p.id==trace.id).all() and (p.sta==trace.sta).all()
            assert abs(p.gen_s-trace.time_s).max()<1e-10 and abs(p.gen_s+.08-p.deadline_s).max()<1e-10
            size=task['payload']
            if task['mixedBytes'] and not old:
                size=np.where(p.gen_s<1.1,250,np.where((p.sta//4+i//4)%2==0,100,400))
            beyond=p.gen_s> (1.600001 if pkt else 1.920001)
            assert (p.send_bytes==np.where(beyond,-999,size)).all(),path
            assert ((p.rx_s<0)|(p.rx_s>=p.gen_s)).all()
            f=pd.read_csv(file('phy.csv'));e=pd.read_csv(file('events.csv'),dtype=str)
            h=e.loc[e.event=='preinfo_hash','time_or_hash'].tolist()
            rep=e[(e.event=='report')&(e.selected_or_users=='1')]
            assert len(h)==1 and len(rep)==s['selected_reports']
            assert s['masked']==(len(rep) if arm=='W' else 0)
            assert (rep.applied==('1' if arm=='A' else '0')).all()
            g=f[(f.basic==1)&(f.time_ns>=1200000000)][['time_ns','users']]
            grant.append(sig(g.to_csv(index=False).encode()))
            ini=(p.gen_s<1.2)&(p.deadline_s>1.2)&((p.rx_s<0)|(p.rx_s>1.2))
            changes=sum(ini!=(p.initial==1))
            if pkt:assert changes==0
            later=(p.gen_s>=1.2)&(p.gen_s<(1.52 if pkt else 1.84))
            timely=(p.rx_s>=p.gen_s)&(p.rx_s<=p.deadline_s+(1e-12 if pkt else 0))
            assert not (ini&later).any() and p.loc[ini|later,'deadline_s'].max()<=(1.600001 if pkt else 1.920001)
            ctrl.append((h,s['selected_time_s'],rep.iloc[:,1:6].values.tolist(),list(p.initial),p.id[ini].tolist()))
            r=dict(**fixed,arm=arm,outside_stop=sum(beyond),boundary_corrections=changes,selected_ms=s['selected_time_s']*1000,decoded=len(rep),
                   later_bytes=int(p.send_bytes[later].sum()),grant_sha=grant[-1],packet_sha=sig(file('packets.csv').read_bytes()),
                   phy_sha=sig(file('phy.csv').read_bytes()))
            for name,m in [('initial',ini),('later',later),('combined',ini|later)]:
                passed=int(sum(m&timely));failed=int(sum(m&((p.rx_s<0)|(p.rx_s>p.deadline_s+(1e-12 if pkt else 0)))))
                assert passed+failed==sum(m)
                r.update({name+'_n':sum(m),name+'_timely':passed,name+'_failed':failed,
                          name:100*passed/sum(m) if sum(m) else np.nan})
            if not pkt:r.update(voltages(p,i))
            rows.append(r)
        assert ctrl[0]==ctrl[1],fixed
        checks.append(dict(**fixed,matched=True,decoded=len(ctrl[0][2]),grant_change=grant[0]!=grant[1]))
    return pd.DataFrame(rows),pd.DataFrame(checks)
if __name__=='__main__':
    if '--refresh' in sys.argv:
        r,ck=evaluate(True)
        assert len(r)==240 and len(ck)==120
        r.to_csv(ref/'runs.csv',index=False);ck.to_csv(ref/'pairs.csv',index=False)
        if '--only' in sys.argv:sys.exit(0)
    r=pd.read_csv(ref/'runs.csv',float_precision='round_trip')
    new,ck=evaluate(False)
    assert len(new)==480 and len(ck)==240
    new.to_csv(out/'runs.csv',index=False);ck.to_csv(out/'pairs.csv',index=False)
    full=pd.concat([r,new],ignore_index=True)
    assert len(full)==720 and not full.duplicated(['case','seed','rule','arm']).any()
    keys=['case','rule','arm']
    full.groupby(keys).mean(numeric_only=True).drop(columns=['i','seed']).to_csv(out/'means.csv')
    metrics=['initial','later','combined','fresh40','weak40','missing','rmse_pu','detection80','complete80','delay_ms','last_ms','later_bytes','decoded']
    effects=[];diffs=[];match=[]
    for (c,rule),u in full.groupby(keys[:2]):
        def arms(case):
            w=full[(full['case']==case)&(full.rule==rule)]
            x,y=[w[w.arm==a].set_index('seed').sort_index() for a in 'AW']
            assert len(x)==20 and x.index.equals(y.index)
            return x,y
        a,b=arms(c)
        if c in prev:
            x,y=arms(prev[c])
            assert a.index.equals(x.index)
            for field in ['grant_sha','phy_sha','packet_sha']:
                match.append(dict(case=c,reference=prev[c],rule=rule,field=field,A=(x[field]==a[field]).sum(),W=(y[field]==b[field]).sum()))
        for m in metrics:
            left,right=a[m],b[m]
            pairs={'A-W':(left,right)}
            if c in prev:pairs.update({'A-baseA':(left,x[m]),'W-baseW':(right,y[m]),'change':(left-right,x[m]-y[m])})
            for kind,(l,r0) in pairs.items():
                v=(l-r0).dropna()
                if v.empty:continue
                n=len(v)
                k=dict(case=c,rule=rule,metric=m,contrast=kind)
                for s,d in v.items():diffs.append(dict(**k,seed=s,left=l.loc[s],right=r0.loc[s],diff=d))
                h=t.ppf(.975,n-1)*v.sem() if n>1 and v.std()>1e-12 else np.nan
                effects.append(dict(**k,n=n,left=l.loc[v.index].mean(),right=r0.loc[v.index].mean(),mean=v.mean(),
                                    lo=v.mean()-h,hi=v.mean()+h,positive=(v>0).sum(),negative=(v<0).sum()))
    effect=pd.DataFrame(effects)
    effect.to_csv(out/'effects.csv',index=False);pd.DataFrame(diffs).to_csv(out/'seed_differences.csv',index=False)
    pd.DataFrame(match).to_csv(out/'identical.csv',index=False)
    print('Validated',len(new),'branches,',len(ck),'new pairs,',ck.grant_change.sum(),'changed grant sequences,',sum(ck.decoded==0),'empty selected exchanges.')
    print(effect.query("metric in ('initial','fresh40') and contrast=='A-W'").round(4).to_string(index=False))
    
