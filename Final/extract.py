import numpy as np,pandas as pd
from pathlib import Path
b=Path('../IJEPES_Matched_Benchmark')
v2=Path('../UORA_IJEPES_Revision_V2')
r=pd.read_csv(b/'analysis/runs.csv')
z=pd.read_csv(v2/'analysis/runs.csv')
stress=z[(z.group=='stress')&(z.arm=='A')].copy()
rates=[]
for row in stress.itertuples():
    times=pd.read_csv(v2/row.trace).time_s
    rates.append(((times>=1.2)&(times<1.84)).sum()*8*row.payload/.64e6)
stress['Mbps']=rates
stress.to_csv('data/stress.csv',index=False)
result=[]
for row in r[r.arm=='A'].itertuples():
    v=pd.read_csv(b/f'inputs/grid{row.i}.csv').v.values.reshape(-1,32)
    t=1200+row.offset+np.arange(80)
    ref=v[(t-1100)//5]
    p=pd.read_csv(b/f'raw/{row.name}_A_packets.csv')
    rec=np.full_like(ref,np.nan)
    for s,g in p[(p.rx_s>=0)&(p.gen_s>=1.1)].groupby('sta'):
        g=g.sort_values('rx_s')
        ix=np.searchsorted(g.rx_s.values*1000,t+1.e-8,side='right')-1
        assert min(ix)>=0
        last=np.maximum.accumulate((g.gen_s.values*1000).round().astype(int))[ix]
        rec[:,s]=v[(last-1100)//5,s]
    assert np.isclose(1000*np.sqrt(np.mean((rec-ref)**2)),row.first_rmse_mpu)
    for j in range(80):
        result.append([row.first,row.seed,row.rule,j,ref[j].min(),1000*np.mean(abs(rec[j]-ref[j])),100*np.mean((rec[j]<.95)&(ref[j]<.95))/np.mean(ref[j]<.95)])
p=pd.DataFrame(result,columns='event seed rule ms min_voltage mae detected_pct'.split())
p.to_csv('data/event.csv',index=False)
print(p.groupby(['event','rule']).mae.mean())
print(stress[['n','Mbps','first_fresh40','first_det80','combined_pct']].round(2).to_string(index=False))
