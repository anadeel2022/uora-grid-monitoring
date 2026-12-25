from pathlib import Path
import csv,numpy as np,pandas as pd
root=Path('../UORA_final_protocol_validation/results/main')
def air(p,end):
 lo=1200000000
 def union(a):
    last=lo; ns=0
    for s,e in sorted(a):
        ns+=max(0,min(end,e)-max(last,s));last=max(last,e)
    return ns/1e6
 with open(p) as f:
    rr=[];other=[]
    for x in csv.DictReader(f):
        s=int(x['time_ns']);e=s+int(x['duration_ns'])
        if e>lo and s<end:(rr if x['report']=='1' else other).append((s,e))
 gross=union(rr);alltx=union(rr+other);ex=alltx-union(other)
 return gross,gross-ex,ex,alltx,sum(min(end,e)-max(lo,s) for s,e in rr)/1e6
a=pd.read_csv('data/original_air.csv');allrows=[]
for r in a.itertuples():
 f=root/f'{r.scheduler}_{r.family}_{r.timing}'/f'{r.seed}_{r.arm}_phy.csv'
 g,o,e,u,sm=air(f,1600000000)
 assert np.allclose([u,sm],[r.channel_tx_occupancy_ms,r.report_transmitter_airtime_ms])
 allrows.append([r.family,r.scheduler,r.timing,r.arm,r.seed,400,g,o,e,u,sm])
for r in pd.read_csv('data/v2.csv').itertuples():
 if r.group!='core':continue
 g,o,e,u,sm=air(Path('../UORA_IJEPES_Revision_V2/raw')/(r.name+'_'+r.arm+'_phy.csv'),1920000000)
 assert np.allclose([g,u],[r.report_ms,r.tx_ms])
 allrows.append([r.first,r.rule,r.timing,r.arm,r.seed,720,g,o,e,u,sm])
s=pd.DataFrame(allrows,columns='family rule timing arm seed window_ms gross overlap exclusive occupancy transmitter_sum'.split())
assert len(s)==720 and np.allclose(s.gross,s.overlap+s.exclusive)
s.to_csv('data/recount.csv',index=False)
print(s.groupby(['window_ms','rule','timing','arm'])[['gross','overlap','exclusive']].mean().round(3))
