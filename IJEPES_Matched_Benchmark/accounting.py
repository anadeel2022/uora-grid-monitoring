import csv,statistics
from collections import defaultdict
def union(l):
    stop=1200000000;total=0
    for s,e in sorted(l):
        total+=max(0,min(e,1920000000)-max(stop,s));stop=max(stop,e)
    return total/1e6
rows=[]
for r in csv.DictReader(open('plan.csv')):
    p=[];q=[];b=[];d=[];trig=None;alltx=[]
    for x in csv.DictReader(open('raw/'+r['name']+'_A_phy.csv')):
        s=int(x['time_ns']);end=s+int(x['duration_ns']);iv=(s,end)
        if x['node']=='32' and (x['report']=='1' or x['basic']=='1'):
            trig='report' if x['report']=='1' else 'basic'
        if end<=1200000000 or s>=1920000000:continue
        alltx.append(iv)
        if x['report']=='1':
            if x['node']=='32':p.append(iv)
            elif trig=='report':q.append(iv)
            else:b.append(iv)
        else:d.append(iv)
    gross=union(p+q+b)
    assert abs(gross-float(next(y for y in csv.DictReader(open('analysis/runs.csv')) if y['name']==r['name'] and y['arm']=='A')['report_ms']))<1e-6
    rows.append([r['rule'],r['seed'],gross,union(p+q),union(b),gross+union(d)-union(alltx),union(alltx)-union(d)])
with open('analysis/airtime.csv','w') as f:
    w=csv.writer(f);w.writerow(['rule','seed','gross_ms','bsrp_and_responses_ms','basic_null_ms','overlap_ms','exclusive_ms']);w.writerows(rows)
for k in sorted(set(r[0] for r in rows)):
    print(k,[round(statistics.mean(r[i] for r in rows if r[0]==k),3) for i in range(2,7)])
