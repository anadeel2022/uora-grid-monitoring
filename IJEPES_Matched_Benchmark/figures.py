import pandas as pd,numpy as np,json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import t
colors={'rr':'#0072B2','backlog':'#CC5100','sa':'#00886A','ra5':'#975793','discovery':'#956600'}
labels={'rr':'Credit RR · 3 RA','backlog':'BSR backlog · 3 RA','sa':'Scheduled only · 0 RA','ra5':'Credit RR · 5 RA','discovery':'Buffer-aware · 3 RA'}
json.dump({k:dict(label=labels[k],color=c) for k,c in colors.items()},open('policy_colors.json','w'),indent=2)
df=pd.read_csv('analysis/runs.csv')
df=df.merge(pd.read_csv('analysis/airtime.csv'),on=['rule','seed'],how='left')
ef=pd.read_csv('analysis/effects.csv')
plt.rcParams.update({'font.size':10,'axes.spines.right':False,'axes.spines.top':False,'axes.spines.left':False,'axes.spines.bottom':False,'pdf.fonttype':42})
def setup():
    fig,ax=plt.subplots(1,2,figsize=(11.3,4.7))
    fig.subplots_adjust(left=.2,right=.967,top=.77,bottom=.25,wspace=.19)
    for a in ax:
        a.set_ylim(-.5,4.5);a.grid(axis='x',alpha=.23);a.set_axisbelow(True);a.tick_params(length=0,pad=6)
        a.set_yticks([])
    ax[0].set_yticks([4,3,2,1,0],labels.values())
    return fig,ax
def save(fig,key):
    for ext in ['png','pdf']:fig.savefig(key+'.'+ext,dpi=190)
    plt.close(fig)
fig,ax=setup()
fig.text(.04,.91,'Voltage measurement freshness after disturbance onset',weight='bold',fontsize=15)
ax[0].set_title('Acquired arm',loc='left',fontsize=12)
ax[1].set_title('Effect of applying the report',loc='left',fontsize=12)
ax[1].axvline(0,ls='--',lw=1,color='#667785')
for j,(k,c) in enumerate(colors.items()):
    a=df[(df.arm=='A')&(df.rule==k)].sort_values('seed').first_fresh40
    y=4-j
    ax[0].scatter(a,y+np.linspace(-.16,.16,20),s=13,alpha=.37,color=c,edgecolors='none')
    ax[0].scatter(a.mean(),y,s=55,marker='D',color=c,edgecolor='white')
    r=ef[(ef.rule==k)&ef.primary].iloc[0]
    ax[1].errorbar(r['mean'],y,xerr=r.upper-r['mean'],fmt='o',color=c,capsize=4,lw=2)
ax[0].set_xlabel('Bus-time with sample age ≤40 ms (%)',labelpad=8)
ax[1].set_xlabel('Acquired minus withheld (percentage points)',labelpad=8)
fig.text(.04,.065,'First 80 ms, 20 paired seeds. Diamonds show means. Intervals use separate 95% families for the four V2 tests and three new tests.',fontsize=9)
save(fig,'Freshness')
fig,ax=setup()
fig.text(.04,.91,'Monitoring error and reporting airtime',weight='bold',fontsize=15)
for a,m,title,xl in zip(ax,['first_rmse_mpu','exclusive_ms'],['Voltage error, first 80 ms','Exclusive reporting, 720 ms'],['RMSE (0.001 p.u.)','Non-overlapping report time (ms)']):
    for j,(k,c) in enumerate(colors.items()):
        v=df[(df.arm=='A')&(df.rule==k)][m]
        a.errorbar(v.mean(),4-j,xerr=t.ppf(.975,19)*v.sem(),fmt='o',color=c,capsize=4,lw=2)
    a.set_title(title,loc='left',fontsize=12);a.set_xlabel(xl,labelpad=8)
fig.text(.04,.065,'Acquired arm, immediate application. Pointwise 95% intervals across 20 seeds. Report time excludes overlap with non-report transmissions.',fontsize=9)
save(fig,'Error_airtime')
