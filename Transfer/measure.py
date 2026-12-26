"""Read the unmodified PHY and packet logs. Run inside the extracted directory."""
import json,csv,sys,hashlib
from pathlib import Path
import numpy as np, pandas as pd
from run import plan, rules
from functools import lru_cache
D=Path('analysis');D.mkdir(exist_ok=True)
assert __debug__,'Keep assertions enabled'
def pct(x):return 100.*np.mean(x) if len(x) else np.nan
def union(f):
    start=1_200_000_000; total=0
    for a,d in zip(f.time_ns,f.duration_ns):
        stop=min(1_560_000_000,a+d)
        total+=max(0,stop-max(a,start));start=max(start,stop)
    return total/1e6
def sig(x):return hashlib.sha256(x).hexdigest()
def users(s):return [int(z) for z in str(s).split(';') if z]
@lru_cache(None)
def read_trace(stem):
    tr=pd.read_csv(stem+'.csv');v=pd.read_csv(stem+'_v.csv')
    assert tr.id.is_unique and tr.time_s.is_monotonic_increasing
    return tr,v
def assess(r,j,bus,curves):
    prefix=j['out'];a=j['arm'];case=r['case'];s=r['seed'];rule=prefix.split('_')[2];n=r['n']
    stem=j['trace'][:-4]
    meta=json.loads(Path(prefix+'_summary.json').read_text())
    key=dict(case=case,i=r['i'],seed=s,event=r['event'],profile=r['profile'],rule=rule,arm=a)
    assert (meta['seed'],meta['arm'],meta['scheduler'],meta['timing'])==(s,a,j['scheduler'],'immediate')
    assert meta['associated_at_t0']==meta['blockack_at_t0']==n
    assert 1.2<=meta['selected_time_s']<1.24
    tr,v=read_trace(stem);q=pd.read_csv(prefix+'_packets.csv')
    f=pd.read_csv(prefix+'_phy.csv',keep_default_na=False)
    assert f.time_ns.is_monotonic_increasing
    assert len(q)==len(tr) and np.array_equal(tr.id,q.id) and np.array_equal(tr.sta,q.sta)
    assert np.max(abs(q.gen_s-tr.time_s))<1e-11 and np.max(abs(q.gen_s+.080-q.deadline_s))<1e-11
    assert ((q.rx_s<0)|(q.rx_s>=q.gen_s)).all() and q.rx_s.max()<=1.560001
    sta=q.sta.to_numpy();g=np.rint(q.gen_s.to_numpy()*1000).astype(int);rx=q.rx_s.to_numpy()*1000
    sizes=np.full(len(g),250)
    if j['mixedBytes']:
        sizes=np.where(g<1100,250,np.where((sta//4+j['scenarioIndex']//4)%2==0,100,400))
    assert (q.send_bytes==sizes).all()
    admit=(g>=1100)&(g<1480)
    assert max(g[admit]+80)<1560
    timely=(rx>=g)&(rx<=g+80+1e-8)
    sent=sum(admit);passed=sum(admit&timely)
    failed=sum(admit&((rx<0)|(rx>g+80+1e-8)))
    assert sent==passed+failed
    # Discrete display grid from t=1100,...,1559 ms. The newest sample always wins.
    newest=np.full((460,n),-1,int)
    ok=(g>=1100)&(rx>=0)&(rx<=1559+1e-8)
    np.maximum.at(newest,(np.ceil(rx[ok]-1e-8).astype(int)-1100,sta[ok]),g[ok])
    newest=np.maximum.accumulate(newest,axis=0)
    t=np.arange(1100,1560)
    st=r['onset'];en=r['clearing'];assert en-st==150
    first=(t>=st)&(t<st+80);ev=(t>=st)&(t<en);re=(t>=en)&(t<en+80)
    affected=(v.event.to_numpy()<.95)
    assert (v.normal>.95).all() and sum(affected)==r['affected'] and len(v)==n
    deficit=np.maximum(0,.95-v.event.to_numpy())
    true=np.where(ev[:,None],v.event.to_numpy(),v.normal.to_numpy())
    display=np.where((newest>=st)&(newest<en),v.event.to_numpy(),v.normal.to_numpy())
    display[newest<0]=np.nan
    observed_low=(display<.95)
    hidden=(~observed_low[ev])[:,affected]
    delay=hidden.sum(axis=0)
    # Independent check using first received post-onset sample, without a display grid.
    first_arrival=np.full(n,150,dtype=int)
    z=(g>=st)&(g<en)&(rx>=0)&(rx<en)
    np.minimum.at(first_arrival,sta[z],np.ceil(rx[z]-1e-8).astype(int)-st)
    assert np.array_equal(first_arrival[affected],delay)
    true_weight=deficit[affected]/deficit.sum()
    weighted=float(delay @ true_weight)
    assert abs(weighted-(hidden@true_weight).sum())<1e-9
    recovery=observed_low[re][:,affected].sum(axis=0)
    age=t[:,None]-newest;age[newest<0]=1000000
    for u,b in enumerate(np.flatnonzero(affected)):
        bus.append(dict(**key,station=b,bus=v.bus.iloc[b],depth=deficit[b],delay_ms=delay[u],late80=int(delay[u]>80),
                        missed=int(delay[u]==150),recovery_ms=recovery[u]))
    if a=='A':
        for stage,y in [('event',hidden@true_weight),('recovery',observed_low[re][:,affected]@true_weight)]:
            curves.append([case,s,rule,stage,*np.round(y*100,8)])
    isrep=f.report==1;poll=f[isrep&(f.node==n)];basic=f[f.basic==1]
    K=9 if rule in ['sa','binary','cucb','cts','range'] else 4 if rule=='ra5' else 6
    assert all(len(set(users(x)))==K for x in poll.users),prefix
    assert all(1<=len(set(users(x)))<=9 for x in basic.users)
    tx_ms=union(f);report_ms=union(f[isrep]);excl=tx_ms-union(f[~isrep])
    assert -.000001<=excl<=report_ms+1e-6 and 0<tx_ms<=360
    matched={}
    if a!='N':
        e=pd.read_csv(prefix+'_events.csv',dtype=str,keep_default_na=False)
        rep=e[(e.event=='report')&(e.selected_or_users=='1')]
        h=e[e.event=='preinfo_hash'].time_or_hash.tolist()
        assert len(h)==1 and len(rep)==meta['selected_reports'],prefix
        assert meta['masked']==(len(rep) if a=='W' else 0)
        assert (rep.applied==('0' if a=='W' else '1')).all()
        matched=dict(hash=h[0],reps=sig(rep.iloc[:,1:6].to_csv(index=False).encode()))
    else:assert meta['masked']==0
    idx=basic[basic.time_ns>=1200000000]
    matched.update(select=meta['selected_time_s'],initial=sig(q.initial.to_numpy(dtype=np.int8).tobytes()),grants=sig(idx[['time_ns','users']].to_csv(index=False).encode()))
    z=dict(**key,n=n,affected=sum(affected),weighted=weighted,delay=delay.mean(),maxdelay=max(delay),det80=pct(delay<=80),complete80=100*int(max(delay)<=80),missed150=sum(delay==150),
          stale=recovery.mean(),stale_depth=recovery@true_weight,missing=pct((newest[first]<0).ravel()),fresh40=pct((age[first]<=40).ravel()),
          fresh20=pct((age[first]<=20).ravel()),fresh80=pct((age[first]<=80).ravel()),rmse=np.sqrt(np.nanmean((display[first]-true[first])**2)),
          offered=sent,received=passed,failed=failed,bytes=sizes[admit].sum(),delivery=pct(timely[admit]),report_ms=report_ms,exclusive_ms=excl,tx_ms=tx_ms,
          polls=sum((poll.time_ns>=1200000000)&(poll.time_ns<1560000000)),selected_ms=meta['selected_time_s']*1000,decoded=meta['selected_reports'])
    return z,matched
def main(quick=False):
    rows=[];bus=[];checks=[];curves=[]
    recs=pd.read_csv('profiles.csv').to_dict('records');jobs=plan()
    assert jobs==json.loads(Path('jobs.json').read_text()) and len(recs)==48
    for p,r in enumerate(recs):
        block=jobs[19*p:19*p+19]
        if quick and not all(Path(j['out']+'_summary.json').exists() for j in block):continue
        ctrl={}
        for j in block:
            z,c=assess(r,j,bus,curves);rows.append(z)
            ctrl[z['rule'],j['arm']]=c
        for k in ['grid','age','rr','backlog']:
            x=ctrl[k,'A'];w=ctrl[k,'W']
            assert all(x[m]==w[m] for m in ['hash','reps','initial','select']),(k,r)
            if (k,'N') in ctrl:
                b=ctrl[k,'N'];assert b['select']==x['select'] and b['initial']==x['initial']
            checks.append(dict(case=r['case'],seed=r['seed'],rule=k,matched=True,hash=x['hash'],contents=x['reps'],
                               grants_changed=int(x['grants']!=w['grants']),skip_present=int((k,'N') in ctrl)))
    data=pd.DataFrame(rows)
    if not quick:
        assert len(data)==912 and len(checks)==192 and len(curves)==1248
        assert (data.groupby('seed').offered.nunique()==1).all() and (data.groupby('seed').bytes.nunique()==1).all()
    print(len(rows),'validated branches',len(checks),'A/W matches and',sum(x['skip_present'] for x in checks),'A/N input checks')
    dst=D if not quick else Path('interim');dst.mkdir(exist_ok=True)
    data.to_csv(dst/'runs.csv',index=False)
    pd.DataFrame(checks).to_csv(dst/'pair_checks.csv',index=False)
    pd.DataFrame(bus).to_csv(dst/'buses.csv',index=False)
    pd.DataFrame(curves,columns=['case','seed','rule','stage',*list(range(150))]).to_csv(dst/'curves.csv',index=False)
if __name__=='__main__':main('--partial' in sys.argv)
