import numpy as np,pandas as pd, json, textwrap
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D
from scipy.stats import t
from pathlib import Path
def read(k):return pd.read_csv('data/'+k+'.csv')
colors=json.load(open('data/policy_colors.json'))
keys=list(colors)
C={k:x['color'] for k,x in colors.items()}
labels=[x['label'] for x in colors.values()]
markers=dict(zip(keys,'os^DP'))
ink='#17334b'; grey='#536677'
mpl.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'text.color':ink,'axes.labelcolor':ink,'xtick.color':ink,'ytick.color':ink,'pdf.fonttype':42,'axes.titleweight':'bold','axes.titlesize':11,'axes.titlepad':11,'xtick.major.size':0,'ytick.major.size':0,'axes.labelpad':7})
def setup(n=2,h=3.55,left=.09,bottom=.21,space=.28):
 f,ax=plt.subplots(1,n,figsize=(10,h),squeeze=False)
 f.subplots_adjust(left=left,right=.975,top=.83,bottom=bottom,wspace=space)
 for a in ax[0]:
    a.grid(axis='x',color='#dfe5e9',lw=.7);a.set_axisbelow(True)
 return f,ax[0]
def titles(ax,ls):
 for j,(a,name) in enumerate(zip(ax,ls)):a.set_title('('+chr(97+j)+')  '+name,loc='left')
def legend(f,num=5):
 f.legend([Line2D([],[],color=C[k],marker=markers[k],ms=5) for k in keys[:num]],labels[:num],loc='lower center',ncol=num,frameon=False,fontsize=8.7,columnspacing=1.25,handlelength=1.5)
def point(a,x,y,k,h=None,open=False):
 a.errorbar(x,y,xerr=h,fmt=markers[k],ms=6,mfc='white' if open else C[k],mew=1.3,color=C[k],lw=1.7,capsize=3)
def rows(ax,n,l):
 for j,a in enumerate(ax):
    a.set(ylim=(-.5,n-.5));a.set_yticks(np.arange(n)[::-1],l if j==0 else ['']*n)
def mark0(a):a.axvline(0,color='#8599a6',ls='--',lw=1)

captions={}
def save(f,id,title,caption):
 f.savefig('Fig_'+id+'.pdf');f.savefig('Fig_'+id+'.png',dpi=300)
 captions[id]=[title,caption];plt.close(f)
captions['1']=['System model and electrical monitoring path','The submitted network and scheduling blocks are retained. Panel (a) illustrates the reference three-RA allocation and original traffic. Panel (b) shows report handling. Panel (c) extends the model to 32 monitored buses on a 33-bus feeder. Bus numbering starts at 1. The diagram uses the core reporting periods. Electrical states generate telemetry with no feedback to grid control.']
r=read('runs');d=r[r.arm=='A']
v=read('core');b=read('bench')
armC=['#0072B2','#D55E00','#009E73']
def armlegend(f):
 f.legend([Line2D([],[],color=c,marker=m,ls='',ms=6) for c,m in zip(armC,'os^')],['Acquired (A)','Withheld (W)','Omitted (N)'],loc='lower center',frameon=False,ncol=3)
def dot(a,x,y,i):
 assert len(x) in (10,20) and x.notna().all()
 a.errorbar(x.mean(),y+(.21-i*.21),xerr=x.sem()*t.ppf(.975,len(x)-1),fmt='os^'[i],ms=4,color=armC[i],lw=1.1,capsize=2)
o=read('cohort_outcomes');z=read('v2');z=z[z.group=='core']
order=[('rr','immediate'),('rr','deferred'),('backlog','immediate'),('backlog','deferred')]
names=['Credit RR · I','Credit RR · D','Backlog · I','Backlog · D']
f,axs=plt.subplots(2,2,figsize=(10,9.2))
f.subplots_adjust(left=.236,right=.97,bottom=.125,top=.94,hspace=.33,wspace=.13)
for j,(a,e,title) in enumerate(zip(axs.flat,['onoff','burst','pv','load'],['On/off traffic','Burst and recovery','PV reduction first','Load increase first'])):
 a.set_title('('+chr(97+j)+')  '+title+'  /  '+('60 stations' if j<2 else '32 stations'),loc='left')
 a.set_ylim(-.6,11.6);a.set_yticks(range(11,-1,-1),[n+'   '+m for n in names for m in ['Initial','Later','Combined']] if j%2==0 else ['']*12,fontsize=8.5)
 a.grid(axis='x',color='#dee5ea');a.set_axisbelow(True)
 for ix,(k,w) in enumerate(order):
    if ix%2==1:a.axhspan(8.5-3*ix,11.5-3*ix,color='#f2f6f8',zorder=-2)
    for l,co in enumerate(['initial','later','all']):
        for i,arm in enumerate('AWN'):
            if j<2:x=o[(o.scheduler==k)&(o.timing==w)&(o.arm==arm)&(o.family==e)&(o.cohort==co)].ratio*100
            else:x=z[(z.rule==k)&(z.timing==w)&(z.arm==arm)&(z['first']==e)][['initial_pct','later_pct','combined_pct'][l]]
            dot(a,x,11-3*ix-l,i)
 a.set_xlabel('Timely delivery (%)')
for aa in axs:
 lo=min(a.get_xlim()[0] for a in aa);hi=max(a.get_xlim()[1] for a in aa)
 for a in aa:a.set_xlim(lo,hi)
armlegend(f)
save(f,'2','Timely delivery for fixed packet cohorts','The upper row shows the original workload means over 20 seeds. The lower row groups monitoring runs by first event, ten seeds per group. Both disturbances occur in each monitoring run. Initial packets were outstanding at the reference time. Later arrivals were enrolled for 320 ms above and 640 ms below. Combined pools packets within each seed. I and D denote immediate and deferred application. Intervals are pointwise 95% t intervals. Axis ranges differ between rows.')
orig=read('effect_summary')
f,ax=setup(left=.21,h=4.4,bottom=.24,space=.27)
for j,a in enumerate(ax):
 rows([a],4,names if not j else ['']*4);mark0(a)
 for i,(k,w) in enumerate(order):
    for h,e in enumerate(['onoff','burst'] if not j else ['A-W','A-N']):
        if j==0:
            q=orig[(orig.scheduler==k)&(orig.timing==w)&(orig.family==e)&(orig.cohort=='initial')].iloc[0]
            val,hw=q.mean_pp,q.high_simultaneous_pp-q.mean_pp
        else:
            q=v[(v.group=='core')&(v.rule==k)&(v.timing==w)&(v.contrast==e)&(v.metric=='first_fresh40')].iloc[0]
            val,hw=q['mean'],q.upper-q['mean']
        point(a,val,3-i+.14-.28*h,k,hw,h==1)
 a.set_xlabel('Difference (percentage points)')
 a.text(.5,-.28,['Filled = on/off     Open = burst/recovery','Filled = A − W     Open = A − N'][j],ha='center',transform=a.transAxes,fontsize=9)
titles(ax,['Initial timely delivery, A − W','Voltage sample freshness'])
save(f,'3','Report-use effects across the two experiments','Left, the original initial-cohort effects for the 60-station workloads. Right, the share of bus-time with a reading aged at most 40 ms in the first 80 ms of a disturbance. A minus W retains the exchange and uses separate simultaneous 95% families of 24 and four contrasts. A minus N includes physical omission and uses pointwise 95% intervals. Each contrast uses 20 paired seeds. I is immediate and D is deferred. The two endpoints differ.')
event=read('event')
f,ax=setup(h=4.1,bottom=.29,space=.17)
for j,(a,e) in enumerate(zip(ax,['pv','load'])):
 for k in keys:
    z=event[(event.event==e)&(event.rule==k)].groupby('ms').mae.mean()
    a.plot(z.index,z,color=C[k],marker=markers[k],markevery=(keys.index(k)*2,12),ms=4,lw=1.6)
 a.set(xlim=(0,80),ylim=(0,24),xticks=[0,20,40,60,80],xlabel='Time after onset (ms)')
 a.grid(axis='y',color='#edf0f2')
 if not j:a.set_ylabel('Mean absolute error (0.001 p.u.)')
titles(ax,['PV generation reduction','Load increase']);legend(f)
save(f,'4','How quickly does the gateway track a voltage change?','Mean absolute voltage error across 32 buses and ten paired traces per first disturbance, with immediate application in the acquired arm. Each millisecond compares the newest received sample with the feeder solution. The traces use abrupt, quasi-static steps. Declining error reflects measurement updates at the gateway, not physical voltage recovery. This time-resolved analysis is descriptive.')
f,ax=setup(3,left=.21,space=.19,h=3.7);rows(ax,5,labels)
air=read('airtime')
for i,k in enumerate(keys):
 z=d[d.rule==k]
 for a,x in zip(ax,[z.first_fresh40,z.first_rmse_mpu,air[air.rule==k].exclusive_ms]):
    point(a,x.mean(),4-i,k,t.ppf(.975,19)*x.sem())
titles(ax,['Freshness','Voltage RMSE','Reporting airtime'])
for a,l in zip(ax,['Fresh bus-time (%)','Error (0.001 p.u.)','Exclusive time (ms)']):a.set_xlabel(l)
save(f,'5','Five polling and scheduling configurations on matched traces','Immediate application in the acquired arm, with means and pointwise 95% intervals over 20 seeds. Freshness and voltage RMSE cover the first 80 ms. Reporting airtime excludes overlap with other transmissions during the 720 ms accounting window. It does not estimate recoverable capacity. The buffer-aware comparator adapts the polling order to a single access category. Use the paired contrasts for inference between rules.')
f,ax=setup(h=4,bottom=.28,space=.22)
for j,a in enumerate(ax):
 for k in keys[:2]:
    z=v[(v.group=='core')&(v.rule==k)&(v.contrast=='A-W')&(v.timing==['immediate','deferred'][j])].set_index('metric').loc[['first_fresh'+str(m) for m in [20,40,80,100]]]
    a.errorbar(np.array([20,40,80,100])+(-1.2 if k=='rr' else 1.2),z['mean'],yerr=z.upper-z['mean'],color=C[k],marker=markers[k],lw=1.6,capsize=3)
 a.set(xlim=(13,107),ylim=(-.85,3.5),xticks=[20,40,80,100],xlabel='Maximum sample age (ms)')
 a.axhline(0,color=grey,ls=':',lw=1)
ax[0].set_ylabel('Gain (percentage points)')
titles(ax,['Immediate application','Deferred application']);legend(f,2)
save(f,'6','How sensitive is the report benefit to the freshness limit?','Acquired minus withheld for the same 20 V2 seed pairs. The prespecified 40 ms limit equals two routine reporting periods and uses the four-test simultaneous intervals. Other limits are exploratory with pointwise intervals. Horizontal offsets separate markers. The comparison holds the MAC lifetime and simulation traces fixed. The 40 ms criterion is an experimental choice, not a utility standard.')
f,ax=setup(h=4,bottom=.29,space=.22)
z=read('stress')
for a,m in zip(ax,['first_fresh40','combined_pct']):
 for n,s in zip([16,32,64,96],'os^D'):
    w=z[z.n==n]
    a.scatter(w.Mbps,w[m],s=47,color=C['backlog'],marker=s,edgecolors='white',lw=.65,label=str(n)+' stations')
 a.set(xscale='log',xlim=(1,170),ylim=(0,106),xlabel='Offered UDP payload (Mbit/s, log scale)')
 a.set_xticks([1,3,10,30,100],['1','3','10','30','100']);a.grid(axis='y',color='#e6e9ec')
ax[0].set_ylabel('Fresh bus-time (%)');ax[1].set_ylabel('On-time packets (%)')
titles(ax,['Measurement freshness','Combined packet delivery'])
f.legend(*ax[0].get_legend_handles_labels(),loc='lower center',ncol=4,frameon=False)
save(f,'7','Monitoring and delivery across 20 joint stress cases','Each point represents one configuration and seed for immediate backlog ordering in the acquired arm. Offered payload is averaged over the 640 ms enrollment interval. Freshness uses the first 80 ms and delivery uses the combined packet cohorts. Station count, sensor redundancy, packet size, reporting period and power vary jointly. The scatter shows the tested range and cannot isolate a density or load effect.')
m=read('archive_mechanism_means');orig=read('effect_summary')
f,ax=setup(left=.21,space=.24,h=3.9,bottom=.26)
rows(ax,4,['RR, on/off','Backlog, on/off','RR, burst/recovery','Backlog, burst/recovery'])
for i,(k,e) in enumerate([('rr','onoff'),('backlog','onoff'),('rr','burst'),('backlog','burst')]):
 q=m[(m['case']==e)&(m.rule==k)&(m.timing=='immediate')].iloc[0]
 y=3-i
 ax[0].plot([q.rescued,q.displaced],[y+.1,y-.1],color=C[k],alpha=.6)
 point(ax[0],q.rescued,y+.10,k);point(ax[0],q.displaced,y-.10,k,open=True)
 q=orig[(orig.scheduler==k)&(orig.family==e)&(orig.timing=='immediate')&(orig.cohort=='initial')].iloc[0]
 point(ax[1],q.mean_pp,y,k,q.high_simultaneous_pp-q.mean_pp)
ax[0].set(xlim=(0,27),xlabel='Mean packet count per seed');mark0(ax[1]);ax[1].set_xlabel('Gain (percentage points)')
titles(ax,['On time in one arm only','Initial-cohort delivery'])
f.text(.51,.04,'Filled (left) = acquired only      Open (left) = withheld only',ha='center',fontsize=9)
save(f,'S1','Why the original packet effects differ across traffic patterns','Original 60-station experiment, immediate application. Panel (a) counts initial packets timely only with or only without the selected updates. Panel (b) averages within-seed delivery differences, with simultaneous 95% intervals across the original 24 tests. Under burst/recovery with backlog ordering, gains and losses nearly cancel. These synthetic workloads differ in both rate and source activity.')
f,ax=setup(3,h=4.6,left=.22,space=.16,bottom=.18)
ordering=[(w,e,k) for w in ['immediate','deferred'] for e in ['onoff','burst'] for k in ['rr','backlog']]
rows(ax,8,[('RR' if k=='rr' else 'Backlog')+(' · on/off' if e=='onoff' else ' · burst')+(' · I' if w=='immediate' else ' · D') for w,e,k in ordering])
for a,col in zip(ax,['initial','later','all']):
 mark0(a)
 for i,(w,e,k) in enumerate(ordering):
    r0=orig[(orig.scheduler==k)&(orig.family==e)&(orig.timing==w)&(orig.cohort==col)].iloc[0]
    point(a,r0.mean_pp,7-i,k,r0.high_simultaneous_pp-r0.mean_pp,w=='deferred')
 a.axhline(3.5,lw=.8,color='#adb6bb')
 a.set_xlabel('Percentage points')
titles(ax,['Initial','Later','Combined'])
save(f,'S2','All 24 original packet-delivery comparisons','Mean acquired-minus-withheld effects over 20 paired seeds per condition with Bonferroni simultaneous 95% intervals. I denotes immediate application and D denotes deferred application. Burst denotes burst/recovery traffic. Panel scales differ. Positive values indicate higher on-time delivery with report use.')
q=read('recount')
f,ax=setup(3,left=.195,space=.19,h=5.1,bottom=.2)
rows(ax,9,['60 STA · RR · I','60 STA · RR · D','60 STA · backlog · I','60 STA · backlog · D','','32 STA · RR · I','32 STA · RR · D','32 STA · backlog · I','32 STA · backlog · D'])
for a,m in zip(ax,['gross','overlap','exclusive']):
 a.axhline(4,color=grey,lw=.8)
 for j,win in enumerate([400,720]):
    for l,(k,w) in enumerate(order):
        for i,arm in enumerate('AWN'):
            x=q[(q.window_ms==win)&(q.rule==k)&(q.timing==w)&(q.arm==arm)][m]*100/win
            assert len(x)==(40 if win==400 else 20)
            a.plot(x.mean(),8-j*5-l+.21-i*.21,marker='os^'[i],color=armC[i],ms=5)
 a.set_xlim(left=0);a.set_xlabel('Window share (%)')
ax[0].set_xlim(0,50);ax[1].set_xlim(0,50);ax[2].set_xlim(0,3.6)
titles(ax,['Gross reporting','Overlap with other TX','Exclusive reporting']);armlegend(f)
save(f,'8','Reporting time and concurrent transmissions','The original 60-station rows average 40 runs per arm across both traffic families over 400 ms. Monitoring rows average 20 runs per arm over 720 ms. Gross time is the union of BSRP and QoS Null intervals. Exclusive time excludes concurrent non-report transmissions. Scales differ. I denotes immediate and D deferred application.')
json.dump(captions,open('captions.json','w'),ensure_ascii=False)
