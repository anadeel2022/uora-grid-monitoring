"""Secondary zero-symmetry sensitivity analysis for report use. Does not replace planned inference."""
import numpy as np,pandas as pd
z=pd.read_csv('previous/v2/runs.csv')
new=pd.read_csv('analysis/runs.csv')
x=pd.concat([z[z.group=='core'],new[~new.rule.isin(['rr','backlog'])]])
rows=[]
for (rule,timing),a in x.groupby(['rule','timing']):
    pivot=a.pivot(index='seed',columns='arm',values='first_fresh40')
    d=np.rint((pivot.A-pivot.W)*25.6).astype(int)
    assert np.allclose((pivot.A-pivot.W)*25.6,d)
    counts={0:1}
    for val in d:
        nxt={}
        for k,v in counts.items():
            for sign in [-1,1]:
                w=k+sign*val;nxt[w]=nxt.get(w,0)+v
        counts=nxt
    p=sum(v for k,v in counts.items() if abs(k)>=abs(d.sum()))/2**len(d)
    m=4 if rule in ['rr','backlog'] else 3
    loo=(d.sum()-d)/19/25.6
    rows.append([rule,timing,d.mean()/25.6,(d>0).sum(),(d==0).sum(),(d<0).sum(),loo.min(),loo.max(),p,min(1,p*m)])
tab=pd.DataFrame(rows,columns='rule timing gain positive zero negative loo_min loo_max signflip_p family_adjusted_p'.split())
tab.to_csv('analysis/sensitivity.csv',index=False)
print(tab.round(5).to_string(index=False))
