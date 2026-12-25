"""Publication figures: one arm, one fixed color across every figure."""
from pathlib import Path
import argparse,json
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import t
p=argparse.ArgumentParser();p.add_argument('--root',required=True);a=p.parse_args();root=Path(a.root);out=root/'figures';out.mkdir(exist_ok=True)
COLORS={'A':'#0072B2','W':'#D55E00','N':'#009E73'}
LABELS={'A':'Acquired report (A)','W':'Withheld information (W)','N':'Omitted exchange (N)'}
(root/'scheme_colors.json').write_text(json.dumps({k:dict(color=COLORS[k],label=LABELS[k]) for k in COLORS},indent=2))
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'ps.fonttype':42,'savefig.bbox':'tight'})
def save(fig,name):
 for ext in ['png','pdf']:fig.savefig(out/f'{name}.{ext}',dpi=220)
 plt.close(fig)
coh=pd.read_csv(root/'analysis/cohort_outcomes.csv');summ=pd.read_csv(root/'analysis/effect_summary.csv');cost=pd.read_csv(root/'analysis/airtime.csv')
cells=list((s,f,tim) for s in ['rr','backlog'] for f in ['burst','onoff'] for tim in ['immediate','deferred'])
fig,axes=plt.subplots(4,2,figsize=(11,12),sharey=True)
for ax,(s,f,tim) in zip(axes.flat,cells):
 d=coh[(coh.scheduler==s)&(coh.family==f)&(coh.timing==tim)]
 for i,arm in enumerate('AWN'):
  means=[];errs=[]
  for c in ['initial','later','all']:
   x=d[(d.arm==arm)&(d.cohort==c)].ratio.dropna()*100;means.append(x.mean());errs.append(t.ppf(.975,len(x)-1)*x.std(ddof=1)/np.sqrt(len(x)))
  ax.errorbar(np.arange(3)+(i-1)*.16,means,yerr=errs,color=COLORS[arm],marker='o',linestyle='none',capsize=3,label=LABELS[arm])
 ax.set_xticks(range(3),['Initial','Later','Combined']);ax.set_title(f'{"Credit RR" if s=="rr" else "BSR backlog"} | {f} | {tim}');ax.set_ylabel('Timely delivery (%)');ax.grid(axis='y',alpha=.2)
fig.legend(*axes.flat[0].get_legend_handles_labels(),loc='lower center',ncol=3);fig.suptitle('Terminal cohort delivery, fixed offered packet identities\nPoints: 20-seed means; bars: descriptive seed-level 95% t intervals',fontsize=12);fig.tight_layout(rect=[0,.04,1,.94]);save(fig,'cohort_delivery')
fig,axes=plt.subplots(1,3,figsize=(13,5.8),sharey=True)
for ax,c in zip(axes,['initial','later','all']):
 for i,(s,f,tim) in enumerate(cells):
  r=summ[(summ.scheduler==s)&(summ.family==f)&(summ.timing==tim)&(summ.cohort==c)].iloc[0]
  ax.errorbar(r.mean_pp,i,xerr=[[r.mean_pp-r.low_simultaneous_pp],[r.high_simultaneous_pp-r.mean_pp]],color=COLORS['A'],marker='o',capsize=3)
 ax.axvline(0,color='0.4',ls='--',lw=.8);ax.set_title(c.capitalize());ax.set_xlabel('A − W timely delivery (percentage points)');ax.grid(axis='x',alpha=.2)
axes[0].set_yticks(range(len(cells)),[f'{"RR" if s=="rr" else "Backlog"} | {f} | {tim}' for s,f,tim in cells]);axes[0].invert_yaxis();fig.suptitle('Information contrast under the same selected physical reporting exchange\n95% simultaneous t intervals, Bonferroni across 24 prespecified contrasts',fontsize=12);fig.tight_layout(rect=[0,0,1,.96]);save(fig,'information_effects')
fig,axes=plt.subplots(1,2,figsize=(12,5))
for ax,col,label in zip(axes,['channel_tx_occupancy_ms','report_transmitter_airtime_ms'],['Channel transmission occupancy (ms)','Summed report transmitter airtime (ms)']):
 for i,arm in enumerate('AWN'):
  means=[cost[(cost.scheduler==s)&(cost.family==f)&(cost.timing==tim)&(cost.arm==arm)][col].mean() for s,f,tim in cells]
  ax.plot(range(8),means,color=COLORS[arm],marker=['o','s','^'][i],label=LABELS[arm])
 ax.set_xticks(range(8),[f'{s}\n{f}\n{tim[:3]}' for s,f,tim in cells],fontsize=8);ax.set_ylabel(label);ax.grid(axis='y',alpha=.2);ax.set_ylim(bottom=0)
 if col=='channel_tx_occupancy_ms':ax.set_ylim(0,400)
fig.legend(*axes[0].get_legend_handles_labels(),loc='lower center',ncol=3);fig.suptitle('Descriptive airtime over the 400 ms terminal observation window\nReporting sum counts concurrent stations separately; channel occupancy uses interval union',fontsize=12);fig.tight_layout(rect=[0,.09,1,.91]);save(fig,'airtime_accounting')
print('Created',len(list(out.glob('*'))),'figure files; fixed scheme colors',COLORS)
