"""Run from Transfer/. No arguments creates the new plan in cross/, never changes jobs.json."""
import sys,time,json,concurrent.futures as cf
from pathlib import Path
import run
main=run.plan()
assert main==json.loads(Path('jobs.json').read_text())
new=[]
for j in main:
    if j['scheduler']=='rr' and j['arm']=='A':
        for rule in ('grantw','pollw','mixc','mixw'):
            new.append(dict(j,scheduler=rule,out='cross/'+j['out'].replace('_rr_','_'+rule+'_')))
assert len(new)==192
p=Path('cross/jobs.json')
if __name__=='__main__':
    if len(sys.argv)==1:
        p.write_text(json.dumps(new,indent=1));sys.exit()
    assert new==json.loads(p.read_text())
    Path('cross/raw').mkdir(exist_ok=True)
    run.exe=str(Path(sys.argv[1]).resolve())
    t=time.monotonic();k=0
    with cf.ThreadPoolExecutor(int(sys.argv[2]) if len(sys.argv)>2 else 6) as pool:
        for i,ok in enumerate(pool.map(run.execute,new),1):
            k+=int(ok)
            if i%12==0:print(i,k,round(time.monotonic()-t,1),flush=True)
    assert k==192

