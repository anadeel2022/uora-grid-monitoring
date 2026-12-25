"""Validate branches and analyze independent seed-level contrasts, without packet pseudoreplication."""
from pathlib import Path
import argparse,json,math
import numpy as np,pandas as pd
from scipy.stats import t
p=argparse.ArgumentParser();p.add_argument('--root',required=True);a=p.parse_args();root=Path(a.root);rows=[];checks=[];changes=[]
def load(prefix):return pd.read_csv(str(prefix)+'_packets.csv'),json.loads(Path(str(prefix)+'_summary.json').read_text()),pd.read_csv(str(prefix)+'_events.csv',dtype=str),pd.read_csv(str(prefix)+'_phy.csv')
def union(intervals):
 intervals=sorted(intervals);total=0;end=-1
 for start,stop in intervals:
  total+=max(0,stop-max(start,end));end=max(end,stop)
 return total
for folder in sorted((root/'results'/'main').glob('*_*_*')):
 scheduler,family,timing=folder.name.split('_')
 for seed in range(1200001,1200021):
  data={arm:load(folder/f'{seed}_{arm}') for arm in 'AWN'}
  pa,sa,ea,fa=data['A'];pw,sw,ew,fw=data['W']
  hashes=lambda e:e.loc[e.event=='preinfo_hash','time_or_hash'].tolist()
  identities=['id','sta','gen_s','deadline_s','initial']
  maskok=sa['selected_reports']==sw['selected_reports'] and sw['masked']==sw['selected_reports'] and sa['masked']==0
  reports=lambda e:e.loc[(e.event=='report')&(e.selected_or_users=='1'),['time_or_hash','source_or_node','tid_or_bytes','size_or_report','isnull_or_basic','prior']].reset_index(drop=True)
  # Prior differs across TIDs only if duplicate reports update a previous report in this same exchange.
  exactReports=reports(ea).drop(columns='prior').equals(reports(ew).drop(columns='prior'))
  c=dict(scheduler=scheduler,family=family,timing=timing,seed=seed,identities_equal=pa[identities].equals(pw[identities]),physical_hash_equal=hashes(ea)==hashes(ew) and len(hashes(ea))==1,selected_reports_equal=exactReports,mask_ok=maskok,selected_reports=sa['selected_reports'])
  checks.append(c)
  def decisions(df):return df[(df.basic==1)&(df.time_ns>=1.2e9)][['time_ns','users']].values.tolist()
  da,dw=decisions(fa),decisions(fw);first=next((i for i in range(min(len(da),len(dw))) if da[i]!=dw[i]),None)
  changes.append(dict(scheduler=scheduler,family=family,timing=timing,seed=seed,first_changed_decision_index=first,changed_decision=da!=dw,A_first=da[first] if first is not None else None,W_first=dw[first] if first is not None else None))
  initial_ids=set(pa.loc[pa.initial==1,'id'])
  for arm,(pk,s,e,phy) in data.items():
   assert pk[['id','sta','gen_s','deadline_s']].equals(pa[['id','sta','gen_s','deadline_s']])
   assert set(pk.loc[pk.initial==1,'id'])==initial_ids
   timely=(pk.rx_s>=pk.gen_s)&(pk.rx_s<=pk.deadline_s+1e-12)
   cohorts={'initial':pk.id.isin(initial_ids),'early':(pk.gen_s>=1.2)&(pk.gen_s<1.28),'late':(pk.gen_s>=1.28)&(pk.gen_s<1.52)}
   cohorts['later']=cohorts['early']|cohorts['late'];cohorts['all']=cohorts['initial']|cohorts['later']
   assert not (cohorts['initial']&cohorts['later']).any()
   for name,m in cohorts.items():
    offered=int(m.sum());success=int((m&timely).sum());assert pk.loc[m,'deadline_s'].max()<=1.600001
    rows.append(dict(scheduler=scheduler,family=family,timing=timing,seed=seed,arm=arm,cohort=name,offered=offered,timely=success,failed=offered-success,undefined=offered==0,ratio=success/offered if offered else np.nan,rx_after_deadline=int((m&(pk.rx_s>pk.deadline_s+1e-12)).sum())))
   period=phy[(phy.time_ns+phy.duration_ns>1.2e9)&(phy.time_ns<1.6e9)].copy()
   period['clipped_ns']=np.minimum(1.6e9,period.time_ns+period.duration_ns)-np.maximum(1.2e9,period.time_ns)
   costs=dict(scheduler=scheduler,family=family,timing=timing,seed=seed,arm=arm,transmitter_airtime_ms=period.clipped_ns.sum()/1e6,report_transmitter_airtime_ms=period.loc[period.report==1,'clipped_ns'].sum()/1e6,channel_tx_occupancy_ms=union((max(1.2e9,r.time_ns),min(1.6e9,r.time_ns+r.duration_ns)) for r in period.itertuples())/1e6,ap_basic_triggers=int(period.loc[period.time_ns>=1.2e9,'basic'].sum()),ap_decisions=s['basic_decisions'],selected_reports=s['selected_reports'])
   # append later to avoid separate global state
   if 'costs_rows' not in globals():costs_rows=[]
   costs_rows.append(costs)
out=root/'analysis';out.mkdir(exist_ok=True)
checks=pd.DataFrame(checks);checks.to_csv(out/'intervention_checks.csv',index=False)
assert len(checks)==160
assert checks[['identities_equal','physical_hash_equal','selected_reports_equal','mask_ok']].all().all(),checks[~checks[['identities_equal','physical_hash_equal','selected_reports_equal','mask_ok']].all(axis=1)]
rows=pd.DataFrame(rows);rows.to_csv(out/'cohort_outcomes.csv',index=False);pd.DataFrame(costs_rows).to_csv(out/'airtime.csv',index=False);pd.DataFrame(changes).to_csv(out/'first_decision_changes.csv',index=False)
pairs=rows.pivot(index=['scheduler','family','timing','seed','cohort'],columns='arm',values='ratio').reset_index();pairs['A_minus_W_pp']=100*(pairs.A-pairs.W);pairs['A_minus_N_pp']=100*(pairs.A-pairs.N);pairs.to_csv(out/'paired_seed_effects.csv',index=False)
summ=[]
for keys,g in pairs.groupby(['scheduler','family','timing','cohort']):
 x=g.A_minus_W_pp.dropna();n=len(x);mean=x.mean();se=x.std(ddof=1)/np.sqrt(n);ordinary=t.ppf(.975,n-1)*se if n>1 else np.nan;simult=t.ppf(1-.05/(2*24),n-1)*se if n>1 else np.nan
 summ.append(dict(zip(['scheduler','family','timing','cohort'],keys),n_seeds=n,mean_pp=mean,low95_pp=mean-ordinary,high95_pp=mean+ordinary,low_simultaneous_pp=mean-simult,high_simultaneous_pp=mean+simult,nonzero_seeds=int((x!=0).sum())))
summ=pd.DataFrame(summ);summ.to_csv(out/'effect_summary.csv',index=False)
patterns=[]
for keys,g in summ.groupby(['scheduler','family','timing']):
 r=g.set_index('cohort');patterns.append(dict(zip(['scheduler','family','timing'],keys),initial_gain=bool(r.loc['initial','low_simultaneous_pp']>0 and r.loc['initial','n_seeds']==20),later_loss=bool(r.loc['later','high_simultaneous_pp']<0 and r.loc['later','n_seeds']==20),all_gain=bool(r.loc['all','low_simultaneous_pp']>0 and r.loc['all','n_seeds']==20)))
patterns=pd.DataFrame(patterns);patterns['joint_pattern']=patterns[['initial_gain','later_loss','all_gain']].all(axis=1);patterns.to_csv(out/'joint_pattern.csv',index=False)
validation=dict(branch_runs=480,matched_scenarios=len(checks),all_intervention_checks_passed=True,selected_exchange_without_reports=int((checks.selected_reports==0).sum()),zero_initial_seed_cohorts=int(((rows.arm=='A')&(rows.cohort=='initial')&(rows.offered==0)).sum()),supported_joint_cells=int(patterns.joint_pattern.sum()),changed_scheduling_scenarios=int(sum(x['changed_decision'] for x in changes)),terminal_accounting='all enrolled application deadlines elapsed; failures include all nondelivery causes')
(out/'validation.json').write_text(json.dumps(validation,indent=2));print(json.dumps(validation,indent=2));print(summ[summ.cohort.isin(['initial','later','all'])].to_string(index=False))
