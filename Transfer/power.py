"""Generate paired inputs. The scheduler only reads send records and a static weight file."""
from pathlib import Path
import csv
import numpy as np
import pandas as pd
import pandapower as pp
import pandapower.networks as pn
root=Path('inputs');root.mkdir(exist_ok=True)
def network(case):
    if case=='bw':
        g=pn.case33bw()
        for b in (13,17,31):pp.create_sgen(g,b,p_mw=.25,q_mvar=0)
        return g,np.arange(1,33),.60
    g=pn.create_cigre_network_lv()
    return g,g.bus.index[g.bus.vn_kv<1].to_numpy(),.46
def solve(g,ids,scale,slack=1.):
    g.load.scaling=np.broadcast_to(scale,len(g.load))
    g.ext_grid.vm_pu=slack
    pp.runpp(g,numba=False,tolerance_mva=1e-9)
    assert g.converged
    return g.res_bus.loc[ids,'vm_pu'].to_numpy(copy=True),float(g.res_ext_grid.p_mw.sum())
def run():
  roster=[]
  for h,case in enumerate(['bw','lv']):
    g,ids,base=network(case);n=len(ids)
    va,_=solve(g,ids,base);vb,_=solve(g,ids,base*1.05)
    d=np.maximum(0,va-vb)
    weight=1.+d/d.max()
    name=[str(i+1) if case=='bw' else g.bus.loc[i,'name'].split()[-1] for i in ids]
    pd.DataFrame(dict(sta=np.arange(n),bus=name,index=ids,reference=va,raised=vb,weight=weight)).to_csv(root/f'{case}_map.csv',index=False)
    np.savetxt(root/f'{case}.weights',weight,fmt='%.16g')
    for i in range(24):
        seed=3610001+1000*h+i
        rng=np.random.default_rng([seed,953])
        kind='sag' if i%2==0 else 'demand'
        mixed=(i//2)%2
        random_scale=rng.uniform(.94,1.06,size=len(g.load))
        normal=base*random_scale
        onset=int(rng.integers(1190,1211))
        clearing=onset+150
        slack=1.; stressed=normal.copy();region='all'
        if kind=='sag':
            slack=1-rng.uniform(.028,.046)
        elif case=='bw':
            stressed=random_scale*rng.uniform(.94,1.12)
        else:
            region='R' if (i//4)%2==0 else 'C'
            include=g.bus.loc[g.load.bus,'name'].str.startswith('Bus '+region).to_numpy()
            stressed[include]=random_scale[include]*rng.uniform(.80,1.00)
        v0,p0=solve(g,ids,normal)
        v1,p1=solve(g,ids,stressed,slack)
        assert v0.min()>.95 and v1.min()<.95 and np.all(v0>=v1-1e-7),(case,i,v0.min(),v1.min())
        prefix=root/f'{case}_{i}'
        pd.DataFrame(dict(sta=range(n),bus=name,normal=v0,event=v1)).to_csv(str(prefix)+'_v.csv',index=False)
        pd.DataFrame(dict(load=g.load.index,grid_bus=g.load.bus,pre_scale=normal,event_scale=stressed)).to_csv(str(prefix)+'_loads.csv',index=False)
        rows=[]
        for st in range(n):
            for t in range(200+2*st,1100,120):rows.append((t,st,'warmup'))
            phase=int(np.random.default_rng([seed,st]).integers(20))
            regular=set(range(1100+phase,1560,20))
            extra=set()
            if abs(v1[st]-v0[st])>=.003:
                for t in (onset,clearing):extra.update(range(t,t+80,5))
            for t in sorted(regular|extra):
                rows.append((t,st,'periodic' if t in regular else 'event'))
        with open(str(prefix)+'.csv','w',newline='') as f:
            w=csv.writer(f);w.writerow(['id','sta','time_s','kind'])
            for k,(t,st,typ) in enumerate(sorted(rows)):w.writerow([k,st,f'{t/1000:.3f}',typ])
        # Avoid locking load and link factors to one sensor group across seeds.
        rotation=int(rng.integers(0,8))
        roster.append(dict(case=case,i=i,n=n,seed=seed,event=kind,region=region,profile='mixed' if mixed else 'uniform',
                   rotation=rotation,slack=slack,onset=onset,clearing=clearing,pre_min=v0.min(),event_min=v1.min(),P0_MW=p0,P1_MW=p1,
                   affected=sum(v1<.95),event_publishers=sum(v0-v1>=.003),packets=len(rows)))
  out=pd.DataFrame(roster);out.to_csv('profiles.csv',index=False)
  print(out.groupby(['case','event'])[['pre_min','event_min','affected','event_publishers']].agg(['min','max']).round(4).to_string())
if __name__=='__main__':run()
