import csv,statistics
rows=[]
for r in csv.DictReader(open('plan.csv')):
    with open('raw/'+r['name']+'_A_phy.csv') as f:
        tx=[x for x in csv.DictReader(f) if 1200000000<=int(x['time_ns'])<1920000000 and x['node']=='32']
    rows.append([r['rule'],r['seed'],sum(int(x['report']) for x in tx),sum(int(x['basic']) for x in tx)])
with open('analysis/trigger_counts.csv','w') as f:
    w=csv.writer(f);w.writerow(['rule','seed','report_trigger','basic_trigger']);w.writerows(rows)
for rule in sorted(set(r[0] for r in rows)):
    print(rule,[statistics.mean(r[j] for r in rows if r[0]==rule) for j in [2,3]])
