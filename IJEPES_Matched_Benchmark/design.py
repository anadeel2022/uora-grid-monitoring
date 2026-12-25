import csv,itertools
from pathlib import Path
import numpy as np
Path('inputs').mkdir(exist_ok=True)
def trace(i,n,period,seed,matched=False):
    v=np.loadtxt(f'inputs/grid{i}.csv',delimiter=',',skiprows=1,usecols=2).reshape(-1,32)
    rows=[]
    for s in range(n):
        rng=np.random.default_rng([seed,s])
        buses=list(range(s,32,n)) if n<=32 else [s%32]
        for t in range(200+2*s,1100,max(120,n*2)):rows.append((t,s,'warmup'))
        phase=int(rng.integers(period))
        routine=set(range(1100+phase,1920,period))
        extra=set()
        for j in np.where((abs(np.diff(v[:,buses],axis=0))>=.003).any(axis=1))[0]+1:
            extra.update(range(1100+5*j,1100+5*j+80,5))
        for t in sorted(routine|extra):
            rows.append((t,s,'periodic' if t in routine else 'event'))
    if matched:
        # same per-station packet counts, dispersed event traffic within each 145 ms window
        origin=int(np.where((np.diff(v,axis=0)!=0).any(axis=1))[0][0]+1)*5+1100
        remap=[x for x in rows if x[2]!='event']
        rng=np.random.default_rng(seed+987654)
        for s in range(n):
            for t0 in [origin,origin+150,1550,1700]:
                num=sum(k=='event' and b==s and t0<=t<t0+80 for t,b,k in rows)
                available=[t for t in range(t0,t0+145) if (t,s,'periodic') not in rows]
                for t in rng.choice(available,num,replace=False):remap.append((int(t),s,'dispersed'))
        assert len(remap)==len(rows)
        rows=remap
    name=f'inputs/t{seed}_{int(matched)}.csv'
    with open(name,'w') as f:
        f.write('id,sta,time_s,kind\n')
        for k,(t,s,kind) in enumerate(sorted(rows)):f.write(f'{k},{s},{t/1000:.3f},{kind}\n')
    return name
def plan():
    rows=[]
    for i in range(20):
        for group in ['core','stress','dispersed']:
            seed=2810001+i+(100 if group=='stress' else 0)
            n,payload,period,power=32,250,20,20
            if group=='stress':
                n=[16,32,64,96][i%4]
                payload=[100,250,500,1000][(i+i//4)%4]
                period=[10,20,50][(i+i//4)%3]
                power=[20,10,2][(i+2*(i//4))%3]
            name=trace(i,n,period,seed,group=='dispersed')
            rules=list(itertools.product(['rr','backlog'],['immediate','deferred'])) if group=='core' else [('backlog','immediate')]
            for rule,timing in rules:
                rows.append([group,i,seed,n,payload,period,power,name,rule,timing,f'{group}_{i}_{rule}_{timing}'])
    with open('plan.csv','w') as f:
        w=csv.writer(f);w.writerow('group i seed n payload period power trace rule timing name'.split());w.writerows(rows)
if __name__=='__main__':plan()
