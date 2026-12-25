"""Compute paired rescue and displacement counts from the original experiment."""
from pathlib import Path
import csv,itertools,sys,pandas as pd
def read(prefix,kind):
    with open(str(prefix)+'_'+kind+'.csv') as f: return list(csv.DictReader(f))
def summarize(key,pa,pw):
    sel=[r for r in read(pa,'events') if r['event']=='report' and r['selected_or_users']=='1']
    changes=sum(r['size_or_report']!=r['prior'] for r in sel)
    new=sum(r['prior'] in ('0','255') and 0<int(r['size_or_report'])<255 for r in sel)
    def grants(p):
        return [(int(r['time_ns']),r['users']) for r in read(p,'phy') if r['basic']=='1' and int(r['time_ns'])>=1200000000]
    a,w=grants(pa),grants(pw)
    assert a and w
    different=next((i for i,(u,v) in enumerate(itertools.zip_longest(a,w)) if u!=v),None)
    def ids(p):
        return {r['id']:float(r['rx_s'])>=0 and float(r['rx_s'])<=float(r['deadline_s']) for r in read(p,'packets') if r['initial']=='1'}
    u,v=ids(pa),ids(pw)
    assert u.keys()==v.keys()
    return dict(**key,decoded=len(sel),changed_code=changes,zero_or_unknown_to_positive=new,first_grant_diff=int(a[0]!=w[0]),first_difference_index_1based=None if different is None else 1+different,initial=len(u),rescued=sum(u[x] and not v[x] for x in u),displaced=sum(v[x] and not u[x] for x in u))
def save(rows,prefix):
    df=pd.DataFrame(rows)
    df.to_csv(prefix+'.csv',index=False)
    df.drop(columns='seed').groupby(['case','rule','timing']).mean().to_csv(prefix+'_means.csv')
if len(sys.argv)>1:
    base=Path(sys.argv[1])/'results/main'
    rows=[]
    for case,rule,timing,seed in itertools.product(['onoff','burst'],['rr','backlog'],['immediate','deferred'],range(1200001,1200021)):
        root=base/f'{rule}_{case}_{timing}'
        rows.append(summarize(dict(case=case,rule=rule,timing=timing,seed=seed),root/f'{seed}_A',root/f'{seed}_W'))
    save(rows,'data/archive_mechanism')
