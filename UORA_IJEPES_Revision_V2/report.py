from pathlib import Path
import pandas as pd,numpy as np,json
from scipy.stats import t
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
o=Path('analysis')
r=pd.read_csv(o/'runs.csv')
x=r[r.group=='core']
a=x[x.arm=='A']
cols=['first_fresh40','first_age','first_rmse_mpu','first_missing','first_det80','first_delay_capped','first_pre','second_fresh40','combined_pct','report_ms']
print('Core by setting, all arms')
print(x.groupby(['rule','timing','arm'])[cols].mean().round(3).to_string())
print('Acquired by first event')
print(a.groupby(['first','rule','timing'])[cols].mean().round(3).to_string())
print('Pre-exchange detection by onset')
print(a.groupby('offset').first_pre.mean())
p=pd.read_csv(o/'paired.csv')
p=p[(p.group=='core')&(p.contrast=='A-W')]
print('Paired core differences')
print(p.groupby(['rule','timing'])[cols].mean().round(3).to_string())
print('Sensitivity, immediate backlog, A')
z=r[(r.rule=='backlog')&(r.timing=='immediate')&(r.arm=='A')]
print(z.groupby('group')[cols].mean().round(3).to_string())
print('Joint stress configurations')
print(z[z.group=='stress'][['n','period','power','payload']+cols].round(2).to_string(index=False))
def pairs(label,u,v):
    d=u.set_index('i')[cols]-v.set_index('i')[cols]
    assert len(d)==20 and d.index.is_unique
    for m in cols:
        w=d[m].dropna()
        h=w.sem()*t.ppf(.975,len(w)-1)
        rows.append([label,m,len(w),w.mean(),w.mean()-h,w.mean()+h,(w>0).sum(),(w<0).sum()])
rows=[]
for rule in ['rr','backlog']:
    b=a[a.rule==rule]
    pairs(rule+' immediate minus deferred',b[b.timing=='immediate'],b[b.timing=='deferred'])
for timing in ['immediate','deferred']:
    b=a[a.timing==timing]
    pairs(timing+' RR minus backlog',b[b.rule=='rr'],b[b.rule=='backlog'])
for g in ['power','dispersed','edge']:
    pairs(g+' minus core',z[z.group==g],z[z.group=='core'])
d=pd.DataFrame(rows,columns='comparison metric n difference lower upper positive negative'.split())
d.to_csv(o/'secondary_pairs.csv',index=False)
print(d[d.metric.isin(['first_fresh40','first_rmse_mpu'])].round(3).to_string(index=False))
colors=json.load(open('scheme_colors.json'))
fig,axes=plt.subplots(1,2,figsize=(12,5.4))
fig.subplots_adjust(left=.175,right=.973,bottom=.23,top=.76,wspace=.22)
fig.text(.036,.91,'Voltage monitoring during the first 80 ms',fontsize=18,weight='bold')
fig.text(.036,.837,'32 stations   /   20 paired seeds   /   10 PV reductions and 10 load increases',fontsize=11)
order=[('rr','immediate'),('rr','deferred'),('backlog','immediate'),('backlog','deferred')]
ef=pd.read_csv(o/'effects.csv');ef=ef[ef.primary].set_index(['rule','timing'])
for j,(rule,timing) in enumerate(order):
    b=x[(x.rule==rule)&(x.timing==timing)]
    for k,arm in enumerate('AWN'):
        axes[0].scatter(b[b.arm==arm].first_fresh40.mean(),3-j+.17*(1-k),s=43,color=colors[arm]['color'],label=['Acquired','Withheld','Omitted'][k] if j==0 else None)
    u=ef.loc[(rule,timing)]
    axes[1].errorbar(u['mean'],3-j,xerr=u.upper-u['mean'],fmt='o',color='#233e61',capsize=4,lw=2)
axes[0].set_yticks([3,2,1,0],['Credit RR, immediate','Credit RR, deferred','Backlog, immediate','Backlog, deferred'])
axes[0].set(xlim=(0,102),xlabel='Bus-time with measurement age ≤40 ms (%)')
axes[1].set_yticks([])
axes[1].axvline(0,ls=':',color='0.4')
axes[1].set_xlabel('Acquired minus withheld (percentage points)')
for ax in axes:
    ax.set_ylim(-.5,3.5);ax.spines[['top','right']].set_visible(False);ax.grid(axis='x',alpha=.2)
axes[0].legend(loc='upper center',bbox_to_anchor=(.5,-.23),ncol=3,frameon=False)
fig.text(.59,.058,'Intervals give 95% family coverage across four contrasts.',fontsize=9)
fig.savefig('V2_monitoring.png',dpi=175)
