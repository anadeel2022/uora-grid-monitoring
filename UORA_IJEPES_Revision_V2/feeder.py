from pathlib import Path
import numpy as np,pandas as pd
import pandapower as pp
from pandapower.networks import case33bw
out=Path('inputs');out.mkdir(exist_ok=True)
net=case33bw()
for b in [13,17,31]:pp.create_sgen(net,b,p_mw=.25,q_mvar=0)
cache={}
def solve(scale,pv):
    if (scale,pv) not in cache:
        net.load.scaling=scale
        net.sgen.p_mw=pv
        pp.runpp(net,numba=False,tolerance_mva=1e-9)
        assert net.converged
        cache[scale,pv]=net.res_bus.loc[1:,['vm_pu','p_mw','q_mvar']].to_numpy(copy=True)
    return cache[scale,pv]
for i in range(20):
    j=i%10
    offset=[-10,0,-5,5,10,0,10,-10,5,-5][j]
    first='pv' if i<10 else 'load'
    second='load' if i<10 else 'pv'
    base=.65
    states={'normal':solve(base,.25),'pv':solve(base,[0,.025][j%2]),'load':solve(base+[.32,.40][j%2],.25)}
    rows=[]
    for t in range(1100,1921,5):
        state=first if 1200+offset<=t<1350+offset else second if 1550<=t<1700 else 'normal'
        for b,(v,p,q) in enumerate(states[state]):
            rows.append([t,b+1,v,p,q,state])
    pd.DataFrame(rows,columns=['ms','bus','v','p','q','state']).to_csv(out/f'grid{i}.csv',index=False)
print(len(cache),'AC solutions')
