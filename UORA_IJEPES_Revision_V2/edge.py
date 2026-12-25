"""Supplemental exploratory contrast, separate from locked core."""
import csv
with open('plan.csv') as f:
    reader=csv.DictReader(f)
    rows=[r for r in reader if r['group']=='core' and r['rule']=='backlog' and r['timing']=='immediate']
with open('edge.csv','w') as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader()
    for r in rows:w.writerow(dict(r,group="edge",power=20,name=r['name'].replace("core","edge")))
