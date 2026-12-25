"""Direct packet replay with per-bus arrival order, separate from the vectorized analysis."""
import csv,json,math
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd
r=pd.read_csv('analysis/runs.csv')
assert len(r)==480 and len(r[['name','arm']].drop_duplicates())==480
assert r.groupby(['group','rule','timing','arm']).size().eq(20).all()
for i in range(20):
    a,b=[pd.read_csv(f'inputs/t{2810001+i}_{j}.csv') for j in (0,1)]
    assert Counter(a.sta)==Counter(b.sta)
    assert a[a.kind!='event'].drop(columns='id').reset_index(drop=True).equals(b[b.kind!='dispersed'].drop(columns='id').reset_index(drop=True))
fres=[];error=[];pre=[]
for row in r.itertuples():
    v=np.loadtxt(f'inputs/grid{row.i}.csv',delimiter=',',usecols=2,skiprows=1).reshape(-1,32)
    assert (v[0]>=.95).all()
    t0=1200+row.offset
    streams=[[] for b in range(32)]
    sent=success=0
    with open('raw/'+row.name+'_'+row.arm+'_packets.csv') as f:
        for p in csv.DictReader(f):
            g=round(1000*float(p['gen_s']));rx=1000*float(p['rx_s'])
            initial=1120<g<1200 and (rx<0 or rx>1200)
            if initial!=bool(int(p["initial"])):assert g==1120 and not initial
            if initial or 1200<=g<1840:
                sent+=1;success+=0<=rx<=g+80+1e-8
            if g>=1100 and rx>=0:
                for b in range(int(p['sta'])%32,32,row.n):
                    streams[b].append((rx,g))
    assert sent==row.initial_n+row.later_n and np.isclose(100*success/sent,row.combined_pct)
    fresh=0;err=[];detected=[];before=[]
    for b,pairs in enumerate(streams):
        pairs.sort();last=-1;j=0
        for t in range(t0,t0+80):
            while j<len(pairs) and pairs[j][0]<=t+1e-8:
                last=max(last,pairs[j][1]);j+=1
            fresh+=last>=t-40
            if last>=0:err.append((v[(last-1100)//5,b]-v[(t-1100)//5,b])**2)
        if v[(t0-1100)//5,b]<.95:
            arrival=min([rx for rx,g in pairs if t0<=g<t0+150 and rx<t0+150]+[math.inf])
            detected.append(arrival<=t0+80+1e-8)
            before.append(arrival<row.exchange_ms)
    assert np.isclose(fresh/25.6,row.first_fresh40)
    assert np.isclose(1000*np.sqrt(np.mean(err)),row.first_rmse_mpu,equal_nan=True)
    assert np.isclose(100*np.mean(detected),row.first_det80)
    pre.append(100*np.mean(before))
r['pre_exact']=pre
print('480 runs verified: initial IDs, combined delivery, first 40 ms age criterion, first-window voltage RMSE, 80 ms detection. All 20 dispersed trace counts matched.')
print('Run-level mean prior detection percentages, exact arrival and 1 ms evaluation')
print(r[r.group=='core'].groupby('first')[['pre_exact','first_pre']].mean())
r[['name','arm','pre_exact']].to_csv('analysis/pre_exact.csv',index=False)
