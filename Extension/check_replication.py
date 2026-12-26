"""Analyze the new block. Cross-check using direct per-bus first arrivals."""
from analyze import evaluate, pd, np, json, t, Path, out
import replicate
from scipy.stats import binomtest
assert __debug__
def measure_direct(jobs,tab,label):
    # Direct per-bus verification without constructing a receiver time series.
    records=[]
    assert len(tab)==len(jobs)
    for job,run in zip(jobs,tab.itertuples(index=False)):
        if job['stations']!=32:continue
        assert job['seed']==run.seed and job['arm']==run.arm and job['scheduler']==run.rule
        s=run.i
        p=pd.read_csv(job['out']+'_packets.csv')
        v=pd.read_csv(f'inputs/grid{s}.csv')
        change=v.loc[v.state!='normal','ms'].min()
        lo=v[(v.ms==change)&(v.v<.95)]
        assert run.onset_ms==change and run.affected==len(lo)
        # grid.csv bus=1..32 is the pandapower index. Conventional bus=station+2.
        valid=p[(p.gen_s*1000>=change-1e-7)&(p.gen_s*1000<change+150-1e-7)&(p.rx_s>=0)]
        rx=valid.groupby('sta').rx_s.min()
        delays=[]
        for row in lo.itertuples(index=False):
            sta=int(row.bus)-1
            z=rx.get(sta,np.nan)
            d=min(150,int(np.ceil(z*1000-1e-8))-change) if np.isfinite(z) else 150
            delays.append(d)
            records.append(dict(case=run.case,rule=run.rule,seed=run.seed,profile=s,arm=run.arm,station=sta,
                       bus=sta+2,voltage=row.v,at_ms=change,delay_ms=d,late=int(d>80),censored=int(d==150)))
        assert abs(np.mean(delays)-run.delay_ms)<1e-9
        assert abs(100*np.mean(np.array(delays)<=80)-run.detection80)<1e-9
        assert max(delays)==run.last_ms and 100*int(max(delays)<=80)==run.complete80
    buses=pd.DataFrame(records)
    z=buses.pivot(index=['case','rule','seed','profile','station','bus','voltage','at_ms'],columns='arm',values='delay_ms').reset_index()
    z.to_csv(out/(label+'_bus_delay.csv'),index=False)
    z[(z.A>80)|(z.W>80)].to_csv(out/(label+'_late_buses.csv'),index=False)
    return buses
def paired(tab,buses,label):
    rows=[];miss=[]
    for (case,rule),z in tab[tab.fresh40.notna()].groupby(['case','rule']):
        n=len(z)//2
        a,b=[z[z.arm==arm].set_index('seed').sort_index() for arm in 'AW']
        assert a.index.equals(b.index) and a.i.equals(b.i)
        win=(a.complete80>b.complete80).sum();loss=(a.complete80<b.complete80).sum()
        p=binomtest(win,win+loss,.5).pvalue if win+loss else np.nan
        k=buses[(buses.case==case)&(buses.rule==rule)]
        miss.append(dict(case=case,rule=rule,n=n,A_all=int(sum(a.complete80>0)),W_all=int(sum(b.complete80>0)),
                         only_A=win,only_W=loss,both=int(((a.complete80>0)&(b.complete80>0)).sum()),
                         neither=int(((a.complete80==0)&(b.complete80==0)).sum()),p_exact=p,
                         affected=int(a.affected.sum()),A_late=int(k[k.arm=='A'].late.sum()),W_late=int(k[k.arm=='W'].late.sum())))
        for metric in ['fresh40','weak40','rmse_pu','missing','delay_ms','last_ms','complete80','detection80','combined','later_bytes']:
            v=a[metric]-b[metric]
            main=metric=='fresh40' and label=='rep'
            x=v.groupby(a.i).mean()
            adj=4 if main else 1
            def half(data):
                return t.ppf(1-.025/adj,len(data)-1)*data.sem() if data.std()>1e-12 else np.nan
            h=half(v); g=half(x)
            rows.append(dict(case=case,rule=rule,n=n,metric=metric,adjustment=adj,A=a[metric].mean(),W=b[metric].mean(),
                       mean=v.mean(),low=v.mean()-h,high=v.mean()+h,profiles=len(x),prof_low=x.mean()-g,prof_high=x.mean()+g))
    df=pd.DataFrame(rows)
    df.to_csv(out/(label+'_intervals.csv'),index=False);ms=pd.DataFrame(miss);ms.to_csv(out/(label+'_complete.csv'),index=False)
    print(ms.to_string(index=False))
    if label=='rep':print(df[df.metric=='fresh40'].round(4).to_string(index=False))
def prior():
    from analyze import jobs
    tab=pd.read_csv(out/'runs.csv')
    paired(tab,measure_direct(jobs,tab,'ext'),'ext')
def new():
    jobs=replicate.plan()
    assert jobs==json.loads(Path('replication.json').read_text())
    df,ck=evaluate(False,jobs)
    assert len(df)==320 and len(ck)==160 and len(df.seed.unique())==40
    assert df.groupby(['case','rule','arm','i']).size().eq(2).all()
    assert not set(df.seed)&set(pd.read_csv('context/runs.csv').seed)
    df.to_csv(out/'rep_runs.csv',index=False);ck.to_csv(out/'rep_pairs.csv',index=False)
    print(len(ck),'matched pairs,',sum(ck.grant_change),'changed grant sequences,',sum(ck.decoded==0),'empty exchanges')
    paired(df,measure_direct(jobs,df,'rep'),'rep')
if __name__=='__main__':
    import sys
    prior()
    if '--only-earlier' not in sys.argv:new()
