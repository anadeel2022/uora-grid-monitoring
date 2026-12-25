from pathlib import Path
import pandas as pd,json,argparse
p=argparse.ArgumentParser();p.add_argument('--root',required=True);a=p.parse_args();root=Path(a.root);b=root/'results'/'feasibility';out={}
for name in ['plain','positive','deferred']:
 x=[pd.read_csv(b/f'{name}_{arm}_events.csv',dtype=str) for arm in 'AW'];h=[e[e.event=='preinfo_hash'].time_or_hash.tolist() for e in x]
 out[name+'_physical_equal']=h[0]==h[1] and len(h[0])==1
 f=[pd.read_csv(b/f'{name}_{arm}_phy.csv') for arm in 'AW'];d=[z[(z.basic==1)&(z.time_ns>=1.2e9)][['time_ns','users']] for z in f]
 out[name+'_decisions_differ']=not d[0].reset_index(drop=True).equals(d[1].reset_index(drop=True))
 out[name+'_first_grants']=[z.head(1).to_dict('records') for z in d]
 if name=='positive':out['positive_first_basic_delayed_in_W']=bool(d[0].iloc[0].time_ns<d[1].iloc[0].time_ns)
 if name=='deferred':out['deferred_first_basic_same']=d[0].head(1).reset_index(drop=True).equals(d[1].head(1).reset_index(drop=True))
for ext in ['packets.csv','phy.csv']:out['placebo_'+ext+'_identical']=(b/f'plain_A_{ext}').read_bytes()==(b/f'plain_P_{ext}').read_bytes()
for n in ['plain_A','plain_W','plain_P','positive_A','positive_W','deferred_A','deferred_W','capacity_A']:
 s=json.loads((b/f'{n}_summary.json').read_text());assert s['associated_at_t0']==s['blockack_at_t0']==60
r=pd.read_csv(b/'capacity_A_packets.csv');out['saturated_observed_payload_mbps']=float(((r.rx_s>=1.2)&(r.rx_s<1.6)).sum()*8000/.4/1e6)
phy=pd.read_csv(b/'capacity_A_phy.csv');q=phy[(phy.time_ns>=1.2e9)&(phy.time_ns<1.6e9)];out['saturated_mean_basic_tx_gap_ms']=float(q.loc[q.basic==1,'time_ns'].diff().mean()/1e6)
assert all(v for k,v in out.items() if isinstance(v,bool))
(b/'control_validation.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
