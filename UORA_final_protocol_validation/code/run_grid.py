"""Fixed, resumable branch execution. Never changes parameters after outcomes."""
import argparse,json,subprocess,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
p=argparse.ArgumentParser();p.add_argument('--binary',required=True);p.add_argument('--root',required=True);p.add_argument('--jobs',type=int,default=6);p.add_argument('--feasibility',action='store_true');a=p.parse_args();root=Path(a.root).resolve();binary=str(Path(a.binary).resolve())
if a.feasibility:
 jobs=[]
 for control,arm,positive,family,timing in [('plain','A',0,'burst','immediate'),('plain','W',0,'burst','immediate'),('plain','P',0,'burst','immediate'),('positive','A',1,'burst','immediate'),('positive','W',1,'burst','immediate'),('capacity','A',0,'saturated','immediate'),('deferred','A',0,'burst','deferred'),('deferred','W',0,'burst','deferred')]:
  jobs.append(dict(seed=1199001,scheduler='rr',family=family,timing=timing,arm=arm,positive=positive,folder=root/'results'/'feasibility',name=f'{control}_{arm}'))
else:
 plan=json.loads((root/'main_plan.json').read_text());jobs=plan['jobs'];
 for j in jobs:j['folder']=root/'results'/'main'/f"{j['scheduler']}_{j['family']}_{j['timing']}";j['name']=f"{j['seed']}_{j['arm']}"
def run(j):
 folder=Path(j['folder']);folder.mkdir(parents=True,exist_ok=True);prefix=folder/j['name']
 if Path(str(prefix)+'_summary.json').exists() and Path(str(prefix)+'_completed.json').exists():return str(prefix),'cached'
 trace=root/'results'/('feasibility' if a.feasibility else 'main')/'traces'/f"{j['family']}_{j['seed']}.csv"
 cmd=[binary,f'--trace={trace}',f'--out={prefix}',f"--seed={j['seed']}",f"--scheduler={j['scheduler']}",f"--timing={j['timing']}",f"--arm={j['arm']}",f"--positive={j.get('positive',0)}"]
 t=time.time()
 with Path(str(prefix)+'.log').open('w') as f:result=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
 if result.returncode:raise RuntimeError(f'{prefix} return {result.returncode}')
 data=json.loads(Path(str(prefix)+'_summary.json').read_text());assert data['selected_time_s']>=1.2,data
 data.update(elapsed_s=time.time()-t,command=cmd)
 Path(str(prefix)+'_completed.json').write_text(json.dumps(data,indent=2));return str(prefix),'done'
started=time.time();completed=0
with ThreadPoolExecutor(max_workers=a.jobs) as pool:
 futures=[pool.submit(run,j) for j in jobs]
 for f in as_completed(futures):
  name,status=f.result();completed+=1
  if completed%12==0 or a.feasibility:print(f'{completed}/{len(jobs)} {status} {name} elapsed={time.time()-started:.1f}s',flush=True)
print('COMPLETE',len(jobs),round(time.time()-started,1),flush=True)
