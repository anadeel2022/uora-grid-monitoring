"""Regenerate quantitative graphics without diverging color keys. No external fonts."""
import json
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from pathlib import Path
from matplotlib.ticker import NullLocator
root=Path("figures");root.mkdir(exist_ok=True)
colors=json.loads(Path('labels.json').read_text())
labels={r:v[0] for r,v in colors.items()};C={r:v[1] for r,v in colors.items()}
order=['grid','age','oldest','shuffled','rr','sa','ra5','discovery','backlog','cucb','range','binary','cts']
cases=['bw','lv'];title=['Baran–Wu 33-bus feeder','CIGRÉ low-voltage network']
ink='#16324A';midtone='#456176';line='#DCE6EC';light='#F1F6F9'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10.2,'pdf.fonttype':42,'ps.fonttype':42,
 'axes.spines.top':False,'axes.spines.left':False,'axes.spines.right':False,'axes.edgecolor':'#b1c3d0',
 'text.color':ink,'axes.labelcolor':ink,'xtick.color':midtone,'ytick.color':ink,'axes.titleweight':'bold',
 'axes.titlecolor':ink,'axes.titlelocation':'left','axes.titlesize':12,'axes.titlepad':11,'axes.axisbelow':True,
 'legend.frameon':False,'xtick.major.size':3,'ytick.major.size':0})
def save(stem):
    f=plt.gcf()
    f.savefig(root/(stem+'.pdf'),dpi=300,facecolor='white',metadata={'CreationDate':None,'ModDate':None})
    f.savefig(root/(stem+'.png'),dpi=260,facecolor='white')
    plt.close(f)
z=pd.read_csv('analysis/runs.csv');df=z[z.arm=='A']
mu=pd.read_csv('analysis/operating.csv').set_index(['case','rule'])
ef=pd.read_csv('analysis/effects.csv')
def make_ys(ax,show,keys,dividers):
    y=np.arange(len(keys))[::-1]
    ax.set_yticks(y,labels=[labels[k] for k in keys] if show else ['']*len(keys))
    ax.set_ylim(-.56,len(keys)-.4)
    ax.tick_params(axis='y',pad=8)
    if keys[0]=='grid':ax.axhspan(y[0]-.48,y[0]+.48,facecolor='#FAF0F2',zorder=-2)
    for b in dividers:ax.axhline(len(keys)-b-.5,lw=.8,color='#b7c7d2')
    if show:
        for l,k in zip(ax.get_yticklabels(),keys):
            if k=='grid':l.set_weight('bold');l.set_color(C[k])
    ax.grid(axis='x',lw=.7,color=line)
    return y
def delays():
    f,axes=plt.subplots(1,2,figsize=(11.5,5.85))
    f.subplots_adjust(left=.199,right=.964,top=.908,bottom=.18,wspace=.22)
    for j,(ax,c) in enumerate(zip(axes,cases)):
        y=make_ys(ax,j==0,order,[4,9])
        ax.set_title(f'({chr(97+j)})  '+title[j])
        a=df[df.case==c]
        ax.set_xscale('log')
        for k,u in zip(order,y):
            v=a[a.rule==k].sort_values('seed').weighted.values
            q1,q3=np.quantile(v,[.25,.75])
            ax.scatter(v,u+np.random.default_rng(100+int(u)).uniform(-.19,.19,len(v)),s=12,c=C[k],alpha=.32,lw=0)
            ax.plot([q1,q3],[u,u],lw=3.7,color=C[k],solid_capstyle='round')
            ax.plot(v.mean(),u,'D',color=C[k],ms=6.6,mec='white',mew=.85)
            ax.text(1.018,u,f'{v.mean():.1f}',transform=ax.get_yaxis_transform(),ha='left',va='center',fontsize=9.3,weight='bold' if k=='grid' else 'normal')
        assert a.weighted.min()>5.5 and a.weighted.max()<163
        ax.set_xlim(5.5,163);ax.set_xticks([6,10,15,25,40,80,150],labels=['6','10','15','25','40','80','150'])
        ax.xaxis.set_minor_locator(NullLocator())
        ax.set_xlabel('Hidden undervoltage (ms, log scale)',labelpad=9)
    f.legend([Line2D([],[],ls='none',marker='o',color=midtone,alpha=.42,ms=5),Line2D([],[],lw=3.7,color=midtone),Line2D([],[],ls='none',marker='D',color=ink,ms=6)],['One profile','Interquartile range','Mean (also printed at right)'],ncol=3,loc='lower center',bbox_to_anchor=(.55,.003))
    save('Fig01_Hidden_duration')
def contrasts():
    keys=order[1:]
    f,axes=plt.subplots(1,2,figsize=(11.55,5.35))
    f.subplots_adjust(left=.19,right=.95,top=.897,bottom=.17,wspace=.25)
    for j,(ax,c) in enumerate(zip(axes,cases)):
        y=make_ys(ax,j==0,keys,[3,8])
        ax.set_title(f'({chr(97+j)})  '+title[j])
        a=ef.query("test=='policy' and case==@c and metric=='weighted'").set_index('right')
        ax.set_xscale('symlog',linthresh=8,linscale=1.5)
        ax.axvline(0,color=ink,lw=1.05)
        for k,u in zip(keys,y):
            v=a.loc[k];m=v['mean']
            ax.errorbar(m,u,xerr=[[m-v.lo],[v.hi-m]],color=C[k],capsize=3,elinewidth=1.5,
                 fmt='o',mfc='white' if v.lo<=0<=v.hi else C[k],mec=C[k],ms=5.7,mew=1.3)
            ax.text(1.016,u,f'{m:+.2f}',transform=ax.get_yaxis_transform(),ha='left',va='center',fontsize=9.1)
        ticks=[-80,-25,-8,-4,0,4];ax.set_xticks(ticks,labels=['−80','−25','−8','−4','0','4'])
        ax.set_xlim(-103,5.5)
        ax.set_xlabel('Voltage-weighted age minus comparator (ms)',labelpad=9)
    f.text(.54,.027,'Filled markers indicate 95% intervals excluding zero after adjustment for 24 contrasts.   Log scale below −8 ms, linear elsewhere.',fontsize=9.15,ha='center')
    save('Fig03_Paired_contrasts')
show=['grid','age','rr','sa','cucb','backlog'];sty=['-','--',':','-.',(0,(4,1,1,1)),(0,(6,2))]
def transitions():
    d=pd.read_csv('analysis/curves.csv')
    f,a=plt.subplots(2,2,figsize=(11.1,6.48))
    f.subplots_adjust(left=.085,right=.98,bottom=.218,top=.913,wspace=.18,hspace=.46)
    for j,case in enumerate(cases):
        for n,stage in enumerate(['event','recovery']):
            ax=a[n,j];L=150 if n==0 else 80
            q=d.query('case==@case and stage==@stage').groupby('rule')[[str(i) for i in range(L)]].mean()
            for r,ls in zip(show,sty):
                ax.step(np.arange(L),q.loc[r],where='post',lw=2 if r=='grid' else 1.65,color=C[r],ls=ls,zorder=4 if r=='grid' else 3)
            ax.set_title('('+chr(97+2*n+j)+')  '+title[j],fontsize=11.3)
            if n==0:ax.axvline(80,color=midtone,lw=1,ls='--');ax.text(83,88,'80 ms',fontsize=8.8,color=midtone)
            ax.set_xlim(0,L);ax.set_ylim(-1,102)
            ax.set_yticks([0,25,50,75,100]);ax.set_xticks([0,20,40,60,80,100,120,150] if n==0 else [0,10,20,30,40,50,60,70,80])
            ax.set_xlabel('Time from onset (ms)' if n==0 else 'Time from clearance (ms)')
            if j==0:ax.set_ylabel('Hidden deficit (%)' if n==0 else 'Stale alarm weight (%)')
            ax.grid(axis='y',color=line,lw=.75)
    f.legend([Line2D([],[],color=C[r],lw=2,ls=l) for r,l in zip(show,sty)],[labels[r] for r in show],ncol=3,loc='lower center',bbox_to_anchor=(.51,.004),handlelength=3.8,fontsize=10.3)
    save('Fig06_Onset_recovery')
def service():
    f,axes=plt.subplots(1,4,figsize=(12,5.85))
    f.subplots_adjust(left=.181,right=.978,top=.88,bottom=.18,wspace=.24)
    for j,(ax,metric,name) in enumerate(zip(axes,['fresh40','delivery','stale','bsrp_ms'],['Fresh readings','Timely packets','Stale alarms','Explicit polling'])):
        y=make_ys(ax,j==0,order,[4,9])
        for k,u in zip(order,y):
            z=[mu.loc[(c,k),metric] for c in cases]
            ax.plot(z,[u+.115,u-.115],color=C[k],lw=1.3,alpha=.56)
            ax.plot(z[0],u+.115,'o',ms=5.5,mfc=C[k],mec=C[k])
            ax.plot(z[1],u-.115,'s',ms=5.3,mfc='white',mec=C[k],mew=1.3)
        ax.set_title(f'({chr(97+j)})  '+name,fontsize=11.35)
        if j<=1:
            ax.set_xlim(0,104);ax.set_xticks([0,25,50,75,100])
        elif j==2:ax.set_xlim(0,mu[metric].max()*1.08)
        else:
            ax.set_xlim(9,11.6);ax.set_xticks([9,9.5,10,10.5,11,11.5]);ax.tick_params(axis='x',labelsize=8.5)
        ax.set_xlabel(['Bus-time (%)','Packets (%)','Per affected bus (ms)','ms per 360 ms'][j],fontsize=9.7,labelpad=8)
    f.legend([Line2D([],[],ls='none',marker='o',color=ink,ms=6),Line2D([],[],ls='none',marker='s',color=ink,mfc='white',ms=6)],title,loc='lower center',bbox_to_anchor=(.54,.007),ncol=2)
    save('Fig07_Operating_tradeoffs')
def reporting():
    f,axes=plt.subplots(1,2,figsize=(11.25,4.05));f.subplots_adjust(left=.2,right=.955,top=.836,bottom=.255,wspace=.24)
    for j,(ax,c) in enumerate(zip(axes,cases)):
        ax.set_title(f'({chr(97+j)})  '+title[j])
        keys=['grid','age','rr','backlog','grid','rr'];yy=[5.5,4.5,3.5,2.5,1,0]
        ax.set_yticks(yy,labels=[labels[k] for k in keys] if j==0 else ['']*6)
        ax.axhline(1.77,color=midtone,lw=.7);ax.axvline(0,color=ink,lw=1)
        for k,u in zip(keys,yy):
            block='report' if u>1 else 'skip'
            x=ef.query("case==@c and test==@block and left==@k and metric=='weighted'").iloc[0];m=x['mean']
            ax.errorbar(m,u,xerr=[[m-x.lo],[x.hi-m]],color=C[k],capsize=3,elinewidth=1.6,fmt='o' if u>1 else 's',ms=6)
            ax.text(1.015,u,f'{m:+.2f}',transform=ax.get_yaxis_transform(),va='center',fontsize=9.2)
        ax.grid(axis='x',color=line,lw=.75)
        ax.set_ylim(-.52,6.02);ax.set_xlabel('Change in hidden duration (ms)',labelpad=9)
    h=ef[ef.test.isin(['skip','report'])&(ef.metric=='weighted')]
    bound=1.1*max(abs(h.lo.min()),abs(h.hi.max()))
    for ax in axes:ax.set_xlim(-bound,bound)
    f.legend([Line2D([],[],marker=k,color=ink,ls='none',ms=6) for k in ['o','s']],['A − W   Use versus withhold (adjusted)','A − N   Use versus skip (pointwise)'],loc='lower center',bbox_to_anchor=(.54,.015),ncol=2)
    save('Fig08_Report_use')
def profile():
    f,axes=plt.subplots(2,2,figsize=(11.5,6.1));f.subplots_adjust(left=.08,right=.98,top=.91,bottom=.16,hspace=.44,wspace=.18)
    prof=pd.read_csv("profiles.csv")
    for j,c in enumerate(cases):
        b=pd.read_csv(f'inputs/{c}_map.csv')
        for g,t in enumerate(['sag','demand']):
            ax=axes[g,j];ax.set_title(f'({chr(97+g*2+j)})  {title[j]}   /   '+('Source dip' if t=='sag' else 'Demand step'),fontsize=11.1)
            vv=[]
            for i in prof.query("case==@c and event==@t").i:
                v=pd.read_csv(f'inputs/{c}_{i}_v.csv').event
                vv.append(np.maximum(0,.95-v.values)*1e3)
            v=np.array(vv)
            ax.scatter(np.tile(b.weight,len(v)),v.ravel(),s=12,alpha=.18,c=midtone,lw=0)
            ax.scatter(b.weight,v.mean(axis=0),s=26,c=C['grid'],ec='white',lw=.5,zorder=4)
            ax.grid(color=line,lw=.7);ax.set_ylim(-1.4,39)
            ax.set_xlim(1,2.05)
            if g==1:ax.set_xlabel('Offline voltage-sensitivity weight')
            if j==0:ax.set_ylabel('Deficit (10⁻³ p.u.)')
    f.legend([Line2D([],[],ls='none',marker='o',ms=5,color=midtone),Line2D([],[],ls='none',marker='o',ms=6,color=C['grid'])],['One bus during one event','Mean per bus over 12 profiles of that event type'],loc='lower center',bbox_to_anchor=(.52,.003),ncol=2)
    save('Fig02_Sensitivity_and_actual_deficit')


def deadline():
    sw=pd.read_csv('analysis/deadline_sweep.csv')
    f,axes=plt.subplots(1,2,figsize=(11.2,4.25))
    f.subplots_adjust(left=.082,right=.98,top=.85,bottom=.31,wspace=.17)
    for j,(ax,case) in enumerate(zip(axes,cases)):
        ax.set_title(f'({chr(97+j)})  '+title[j])
        ax.grid(axis='y',color=line,lw=.7)
        ax.set_xlim(0,149)
        ax.set_xticks([0,20,40,60,80,100,120,149])
        ax.set_ylim(-.4,25);ax.set_yticks(range(0,25,6))
        ax.set_xlabel('Time allowed from event onset (ms)',labelpad=6)
        if j==0:ax.set_ylabel('Complete profiles out of 24')
        for sec in [40,80]:
            ax.axvline(sec,lw=.9,c=midtone,ls=':')
        for r,ls in zip(show,sty):
            q=sw.query("case==@case and rule==@r")
            ax.step(q.ms,q.all_detected,where='post',ls=ls,lw=1.95 if r=='grid' else 1.6,c=C[r],zorder=5 if r=='grid' else 3)
    f.legend([Line2D([],[],color=C[r],lw=2,ls=l) for r,l in zip(show,sty)],[labels[r] for r in show],ncol=3,loc='lower center',bbox_to_anchor=(.51,.006),handlelength=3.8,fontsize=10.2)
    save('Fig05_All_bus_deadlines')
delays();contrasts();transitions();service();reporting();profile();deadline()


def crossed():
    e=pd.read_csv('cross/analysis/effects.csv')
    e=e[e.metric=='weighted']
    col={'grantw':'#4051A0','grid':C['grid'],'mixc':'#875D14','mixw':'#307655','pollw':'#65568B'}
    names=['Weighted vs credit grant, credit polls','Weighted vs credit grant, weighted polls','Weighted vs credit grant, CUCB polls',
           'Weighted vs credit polls, credit grants','Weighted vs credit polls, weighted grants',
           'Weighted vs CUCB polls, credit grants','Weighted vs CUCB polls, weighted grants',
           'Full rule vs CUCB with credit grants','CUCB with 3 vs 0 random slots']
    f,axes=plt.subplots(1,2,figsize=(12.05,5.09));f.subplots_adjust(left=.326,right=.951,top=.88,bottom=.195,wspace=.27)
    for j,(ax,case) in enumerate(zip(axes,cases)):
        q=e[e.case==case]
        yy=[9,8,7,5.6,4.6,3.6,2.6,1.2,.2]
        ax.set_yticks(yy,labels=names if j==0 else ['']*9)
        ax.set_ylim(-.38,9.65);ax.tick_params(axis='y',labelsize=10,pad=9)
        ax.set_title(f'({chr(97+j)})  '+title[j],fontsize=11.5)
        ax.set_xlim(-14.5,8.1);ax.set_xticks([-12,-8,-4,0,4,8]);ax.axvline(0,color=ink,lw=.95)
        ax.grid(axis='x',color=line,lw=.72)
        for b in [6.32,1.9]:ax.axhline(b,color='#b1c3d0',lw=.8)
        for i,(r,u) in enumerate(zip(q.itertuples(),yy)):
            color=col[r.left]
            ax.errorbar(r.mean,u,xerr=[[r.mean-r.lo],[r.hi-r.mean]],fmt='o',color=color,
                        mfc='white' if r.lo<=0<=r.hi else color,ms=5.7,mew=1.15,capsize=3,elinewidth=1.5)
            ax.text(1.012,u,f'{r.mean:+.2f}',transform=ax.get_yaxis_transform(),ha='left',va='center',fontsize=9.2)
        ax.set_xlabel('Change in hidden duration (ms)',labelpad=8)
    f.text(.52,.038,'First rule minus second.  Filled markers indicate intervals excluding zero across 18 exploratory contrasts.',ha='center',fontsize=9.7)
    save('Fig04_Poll_and_grant_controls')
if Path('cross/analysis/effects.csv').exists():crossed()

