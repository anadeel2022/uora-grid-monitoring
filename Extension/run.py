"""Generate or replay the extension. See PLAN.md. Use a fresh folder for a new build."""
import time, argparse, json, subprocess, concurrent.futures as cf
from pathlib import Path
def plan():
    jobs=[]
    for i in range(20):
        for c in ('onoff','mixed','burst','rings','joint','single'):
            pkt=c in ('onoff','burst')
            seed=(1200001 if pkt else 2810001)+i
            for rule in ('rr','backlog'):
                for arm in ('A','W'):
                    jobs.append(dict(out=f'raw/{c}_{i}_{rule}_{arm}',seed=seed,scenarioIndex=i,
                        scheduler=rule,arm=arm,timing='immediate',stations=60 if pkt else 32,
                        trace=f'inputs/{c}_{seed}.csv' if pkt else f'inputs/t{seed}_0.csv',
                        payload=1000 if pkt else 250,originalStop=int(pkt),radius=20 if pkt else 10,
                        power=20,mixedBytes=int(c in ('mixed','joint')),rings=int(c in ('rings','joint')),
                        singleCharge=int(c=='single')))
    return jobs

def execute(j):
    log=Path(j['out']+'.log')
    summary=Path(j['out']+'_summary.json')
    if summary.exists() and all(Path(j['out']+'_'+k+'.csv').stat().st_size>0 for k in ['phy','packets','events']):
        s=json.loads(summary.read_text())
        if s['seed']==j['seed'] and s['scheduler']==j['scheduler'] and s['arm']==j['arm']:return True
    with log.open('w') as out:
        code=subprocess.run([binary]+[f'--{k}={v}' for k,v in j.items()],stdout=out,stderr=out).returncode
    if code!=0 or not summary.exists():
        print('FAILED',j['out'],flush=True)
        return False
    if not log.stat().st_size:log.unlink()
    return True

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('exe',nargs='?')
    p.add_argument('--jobs',type=int,default=6)
    args=p.parse_args()
    jj=plan()
    assert len(jj)==480
    if args.exe is None:
        Path('plan.json').write_text(json.dumps(jj,indent=1))
    else:
        assert json.loads(Path('plan.json').read_text())==jj
        binary=Path(args.exe).resolve()
        Path('raw').mkdir(exist_ok=True)
        t=time.time()
        ok=0
        with cf.ThreadPoolExecutor(args.jobs) as pool:
            for n,f in enumerate(cf.as_completed([pool.submit(execute,j) for j in jj]),1):
                ok+=int(f.result())
                if n%12==0:print(n,ok,round(time.time()-t,1),flush=True)
        assert ok==480
