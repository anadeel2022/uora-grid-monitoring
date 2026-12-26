"""Create the review figures. Run from Extension/. Vector PDFs plus PNG previews."""
import json
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.lines import Line2D
P=Path('plots');P.mkdir(exist_ok=True)
C={k:v['color'] for k,v in json.loads(Path('context/policy_colors.json').read_text()).items()}
navy='#173650'; grey='#445D70';teal='#006B63';grid='#dbe4e9'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9.5,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.left':False,
    'axes.spines.right':False,'axes.edgecolor':'#a8bac7','text.color':navy,'axes.labelcolor':navy,'xtick.color':grey,'ytick.color':navy})
def save(n):
    plt.savefig(P/(n+'.pdf'),facecolor='white',metadata={'CreationDate':None,'ModDate':None})
    plt.savefig(P/(n+'.png'),dpi=240,facecolor='white')
    plt.close()
def axis(ax,y,labs,xlim,ticks,title,label,zero=True):
    ax.set_xlim(*xlim);ax.set_xticks(ticks);ax.set_yticks(y,labels=labs)
    ax.tick_params(axis='y',length=0,pad=7)
    ax.tick_params(axis='x',length=2.5)
    ax.set_ylim(min(y)-.6,max(y)+.62)
    ax.grid(axis='x',color=grid,linewidth=.65);ax.set_axisbelow(True)
    if zero:ax.axvline(0,color='#7d929e',lw=1.05)
    ax.set_title(title,fontsize=11.5,weight='bold',color=navy,loc='left',pad=8);ax.set_xlabel(label,labelpad=7)
def interval(ax,row,y,c,hollow=False):
    q=row['mean']
    lo,hi=(row['prof_low'],row['prof_high']) if hollow else (row['low'],row['high'])
    ax.errorbar(q,y,xerr=[[q-lo],[hi-q]],fmt='o',ms=5.5,mec=c,mfc='white' if hollow else c,
           ecolor=c,elinewidth=1.2 if hollow else 1.8,capsize=3,mew=1.15,zorder=4)
def replication():
    d=pd.read_csv('analysis/rep_intervals.csv').set_index(['case','rule','metric'])
    fig,(a,b)=plt.subplots(1,2,figsize=(9.25,3.45),gridspec_kw={'width_ratios':[1.14,1]})
    fig.subplots_adjust(left=.224,right=.97,top=.85,bottom=.285,wspace=.16)
    y=[3.4,2.4,1,0]
    keys=[('base','rr'),('base','backlog'),('both','rr'),('both','backlog')]
    names=['Uniform  /  Credit RR','Uniform  /  Backlog','Mixed  /  Credit RR','Mixed  /  Backlog']
    axis(a,y,names,(-.44,2.54),[0,.5,1,1.5,2,2.5],'(a)  Freshness change','A − W (percentage points)')
    axis(b,y,['']*4,(-2.5,2.5),[-2,-1,0,1,2],'(b)  Detection delay change','A − W (ms)')
    for ax in (a,b):ax.axhline(1.7,color=grid,ls='-',lw=.8)
    for (k,r),yy in zip(keys,y):
        for hollow in [False,True]:interval(a,d.loc[k,r,'fresh40'],yy+(.125 if not hollow else -.125),C[r],hollow)
        interval(b,d.loc[k,r,'delay_ms'],yy,C[r])
    h=[Line2D([],[],ls='none',mec=navy,marker='o',mfc=x,ms=6) for x in [navy,'white']]
    fig.legend(h,['40 seed pairs','20 profile averages (freshness only)'],loc='lower center',bbox_to_anchor=(.54,.0),ncol=2,frameon=False)
    save('Monitoring_replication')
def sensitivity():
    d=pd.read_csv('analysis/effects.csv').query("contrast=='A-W' and metric=='fresh40'").set_index(['case','rule'])
    fig,(a,b)=plt.subplots(1,2,figsize=(9.25,3.5))
    fig.subplots_adjust(left=.208,right=.975,top=.865,bottom=.265,wspace=.17)
    y=[4,3,2,1,0];keys=['core','mixed','rings','joint','single']
    axis(a,y,['Uniform reference','Mixed payloads','Unequal links','Both changes','Single debit'],(60,101),[60,70,80,90,100],'(a)  Freshness with reports','Fresh bus-time (%)',False)
    axis(b,y,['']*5,(-1.3,4.2),[-1,0,1,2,3,4],'(b)  Within-rule change','A − W (percentage points)')
    for ax in (a,b):ax.axhline(.5,color=grid,ls='-',lw=.9)
    for k,yy in zip(keys,y):
        for r,off in [('rr',.15),('backlog',-.15)]:
            v=d.loc[k,r];x=v.left
            a.plot(x,yy+off,'o',color=C[r],ms=5.3)
            a.text(x+(1.1 if x<85 else -1.1),yy+off,f'{x:.2f}',va='center',ha='left' if x<85 else 'right',color=C[r],fontsize=8.7)
            interval(b,{'mean':v['mean'],'low':v.lo,'high':v.hi},yy+off,C[r])
    h=[Line2D([],[],color=C[k],ls='-',marker='o',ms=5) for k in ['rr','backlog']]
    fig.legend(h,['Credit RR','BSR backlog'],loc='lower center',bbox_to_anchor=(.54,.0),ncol=2,frameon=False)
    save('Monitoring_sensitivity')
def schematic():
    fig,ax=plt.subplots(figsize=(10.3,6.12));fig.subplots_adjust(0,0,1,1)
    ax.set_xlim(0,100);ax.set_ylim(0,60);ax.axis('off')
    def txt(x,y,s,sz=10,c=navy,b=False,ha='center'):
        ax.text(x,y,s,ha=ha,va='center',fontsize=sz,color=c,weight='bold' if b else 'normal',linespacing=1.25)
    def rect(x,y,w,h,s,face='#F1F6F9',edge='#afc2ce',col=navy,sz=10,b=False):
        box=FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.04,rounding_size=.65',lw=1,facecolor=face,edgecolor=edge)
        ax.add_patch(box);txt(x+w/2,y+h/2,s,sz,col,b)
    def arrow(x,y,u,v,c=grey):
        ax.add_patch(FancyArrowPatch((x,y),(u,v),arrowstyle='-|>',color=c,mutation_scale=10,lw=1.25,shrinkA=1,shrinkB=1))
    def line(x,y,u,v):
        ax.plot([x,u],[y,v],color=grey,lw=1.12,solid_capstyle='round')
    txt(1,58,'(a)   Voltage measurements and scheduled uplink data',12.4,navy,True,'left')
    rect(1,46,18,8.2,'33-bus feeder\nAC voltage traces')
    rect(24,46,19,8.2,'32 publishers\nLocal queues')
    rect(60,46,16,8.2,'Access point\nUL scheduler')
    rect(81,46,18,8.2,'Local monitor\nLatest readings','#E5F5F1','#66a49b',teal)
    arrow(19,50.1,24,50.1);arrow(76,50.1,81,50.1)
    arrow(43,51.5,60,51.5);txt(51.5,53.1,'Reports and data',8.5,grey)
    arrow(60,48.9,43,48.9);txt(51.5,47.15,'Triggers',8.5,grey)
    txt(1,42.9,'The scheduler sees reported queues. The monitor uses voltage samples and generation times.',10,grey,False,'left')
    ax.plot([1,99],[40.4,40.4],lw=.85,color=grid)
    txt(1,37.9,'(b)   What the access point does at the selected polling opportunity',12.4,navy,True,'left')
    txt(1,34.6,'Condition',9.6,grey,True,'left');txt(22,34.6,'Before grant selection',9.6,grey,True,'left')
    txt(65.8,34.6,'Scheduling',9.6,grey,True);txt(89.1,34.6,'After construction',9.6,grey,True)
    for i,(name,act) in enumerate([('A   Immediate','Poll and store the decoded updates'),('A   Deferred','Poll and hold the decoded updates'),('W   Withheld','Poll and discard the selected updates'),('N   Omitted','Skip this poll and use existing state')]):
        y=30.25-i*6.2
        rect(1,y-2.32,18.4,4.64,name,'#e9f0f6','#b7cbd7',navy,9.4,True)
        rect(21.7,y-2.32,31.8,4.64,act,'white','#b7cbd7',navy,9.3)
        arrow(19.4,y,21.7,y);line(53.5,y,55.6,y)
    line(55.6,11.65,55.6,30.25);arrow(55.6,20.95,58.1,20.95)
    rect(58.1,14.8,15.6,12.3,'Build Basic\ngrant\n\nUsers, RUs\nand duration','#EAF2F7','#94adbf',navy,9.7,True)
    arrow(73.7,20.95,76.4,20.95);line(76.4,20.95,76.4,27.6);arrow(76.4,27.6,79.1,27.6)
    rect(79.1,23.7,19.8,7.8,'Update credits,\nthen store any\npending reports','#e5f5f1','#66a49b',teal,9.6)
    arrow(89,23.7,89,17.55)
    rect(79.1,10.05,19.8,7.5,'Transmit scheduled\nuplink data','#e5f5f1','#66a49b',teal,9.6)
    txt(1,5.9,'Only a successful grant construction releases pending updates. A failed attempt keeps them pending.',9.55,grey,False,'left')
    txt(1,2.6,'Data-carried queue reports update the access point normally in every condition.',9.55,grey,False,'left')
    save('Figure_1_concept')
replication();sensitivity();schematic()
