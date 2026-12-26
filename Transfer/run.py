"""Freeze branch commands or execute them from this directory, using a single executable."""
from pathlib import Path
import json,csv,sys,concurrent.futures as cf,time,subprocess,random,os
rules='rr backlog sa ra5 discovery binary cucb range cts oldest age grid shuffled'.split()
def plan(create=False):
    jobs=[]
    for r in csv.DictReader(open('profiles.csv')):
        case=r['case'];i=int(r['i']);seed=int(r['seed'])
        mix=int(r['profile']=='mixed')
        wfile=f'inputs/{case}.weights'
        shfile=f'inputs/{case}_{i}.perm'
        if create:
            w=Path(wfile).read_text().splitlines()
            random.Random(seed+17).shuffle(w)
            Path(shfile).write_text('\n'.join(w)+'\n')
        for rule in rules:
            arms='AWN' if rule in ('grid','rr') else ('AW' if rule in ('backlog','age') else 'A')
            for arm in arms:
                jobs.append(dict(out=f'raw/{case}_{i}_{rule}_{arm}',seed=seed,scenarioIndex=int(r['rotation']),
                      scheduler='grid' if rule=='shuffled' else rule,arm=arm,timing='immediate',stations=int(r['n']),
                      trace=f'inputs/{case}_{i}.csv',payload=250,originalStop=0,radius=10,power=20,
                      mixedBytes=mix,rings=mix,singleCharge=0,transfer=1,stop=1.560001,
                      weights=shfile if rule=='shuffled' else wfile))
    assert len(jobs)==912 and len({x['out'] for x in jobs})==912
    return jobs
def execute(j):
    root=j['out'];log=Path(root+'.log')
    summary=Path(root+'_summary.json')
    if summary.exists():
        s=json.loads(summary.read_text())
        assert s['seed']==j['seed'] and s['scheduler']==j['scheduler'] and s['arm']==j['arm']
        assert all(Path(root+'_'+z+'.csv').stat().st_size>0 for z in ['phy','packets','events'])
        return True
    with log.open('w') as f:
        p=subprocess.run([exe]+[f'--{k}={v}' for k,v in j.items()],stdout=f,stderr=f)
    if p.returncode or not summary.exists():
        print('FAIL',root,p.returncode,flush=True);return False
    if not log.stat().st_size:log.unlink()
    return True
if __name__=='__main__':
    if len(sys.argv)==1:
        Path('jobs.json').write_text(json.dumps(plan(True),indent=1));sys.exit()
    jobs=plan()
    assert jobs==json.loads(Path('jobs.json').read_text())
    exe=str(Path(sys.argv[1]).resolve());Path('raw').mkdir(exist_ok=True)
    start=time.monotonic();k=0
    with cf.ThreadPoolExecutor(int(sys.argv[2]) if len(sys.argv)>2 else 6) as pool:
        for n,ok in enumerate(pool.map(execute,jobs),1):
            k+=int(ok)
            if n%19==0:print(n,k,round(time.monotonic()-start,1),flush=True)
    assert k==len(jobs)
