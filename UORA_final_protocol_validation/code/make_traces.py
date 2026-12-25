from pathlib import Path
import numpy as np,csv,argparse
p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--seeds',type=int,nargs='+',required=True);a=p.parse_args();out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
for seed in a.seeds:
 for family in ['burst','onoff','saturated']:
  rng=np.random.default_rng(seed);rows=[]
  for sta in range(60):
   # Sparse common initialization establishes all BlockAck agreements before MU operation.
   for t in np.arange(.20+.002*sta,1.10,.12):rows.append((sta,float(t)))
   step=.0005
   for j,t0 in enumerate(np.arange(1.10,1.601,step)):
    if family=='burst':scale=1.6 if 1.16<=t0<1.24 else .7
    elif family=='onoff':scale=2.0 if (j//160+sta)%2==0 else 0
    else:scale=3
    for t in t0+rng.uniform(0,step,size=rng.poisson(75*scale*step)):
     if t<1.601:rows.append((sta,float(t)))
  rows.sort(key=lambda x:(x[1],x[0]))
  with (out/f'{family}_{seed}.csv').open('w',newline='') as f:
   w=csv.writer(f);w.writerow(['id','sta','time_s']);w.writerows((i,s,f'{t:.12f}') for i,(s,t) in enumerate(rows))
