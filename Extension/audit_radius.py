"""Audit all enrolled on-time status changes when replaying 2 m traces at 20 m."""
from pathlib import Path
import pandas as pd
from run import plan
def timely(p):
    return (p.rx_s>=p.gen_s)&(p.rx_s<=p.deadline_s+1e-12)
diff=[];total=0
for j in plan():
    if j['stations']!=60:continue
    c=j['out'].split('/')[1].split('_')[0]
    pre=j['out'].replace('raw/'+c,'reference/raw/'+c+'2')
    x,y=[pd.read_csv(f+'_packets.csv') for f in [pre,j['out']]]
    assert x.drop(columns='rx_s').equals(y.drop(columns='rx_s'))
    m=(x.initial==1)|((x.gen_s>=1.2)&(x.gen_s<1.52))
    total+=m.sum()
    for idx in x.index[m & (timely(x)!=timely(y))]:
        diff.append(dict(case=c,rule=j['scheduler'],seed=j['seed'],arm=j['arm'],packet_id=x.id[idx],sta=x.sta[idx],
                       deadline_s=x.deadline_s[idx],rx_2m_s=x.rx_s[idx],rx_20m_s=y.rx_s[idx],
                       margin_2m_ns=1e9*(x.deadline_s[idx]-x.rx_s[idx]),margin_20m_ns=1e9*(x.deadline_s[idx]-y.rx_s[idx])))
print(total,'enrolled records,',len(diff),'different outcomes')
d=pd.DataFrame(diff)
d.to_csv('analysis/radius_boundary.csv',index=False)
print(d.head().to_string(index=False))
