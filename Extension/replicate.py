import run, json, sys, time
from pathlib import Path
from context.design import trace
from concurrent.futures import ThreadPoolExecutor
def plan(write=False):
    jobs=[]
    for j in range(40):
        i=j%20;seed=2910001+j
        path=trace(i,32,20,seed) if write else f'inputs/t{seed}_0.csv'
        for case in ['base','both']:
            for rule in ['rr','backlog']:
                for arm in 'AW':
                    jobs.append(dict(out=f'replication/{case}_{j}_{rule}_{arm}',seed=seed,scenarioIndex=i,
                          scheduler=rule,arm=arm,timing='immediate',stations=32,trace=path,payload=250,
                          originalStop=0,radius=10,power=20,mixedBytes=int(case=='both'),rings=int(case=='both'),
                          singleCharge=0))
    assert len(jobs)==320
    return jobs
if __name__=='__main__':
    if len(sys.argv)==1:
        Path('replication.json').write_text(json.dumps(plan(True),indent=1))
    else:
        jobs=plan()
        assert json.loads(Path('replication.json').read_text())==jobs
        run.binary=Path(sys.argv[1]).resolve()
        Path('replication').mkdir(exist_ok=True)
        t=time.time();num=0
        with ThreadPoolExecutor(int(sys.argv[2]) if len(sys.argv)>2 else 6) as pool:
            for j,f in enumerate(pool.map(run.execute,jobs),1):
                num+=int(f)
                if j%20==0:print(j,num,round(time.time()-t,1),flush=True)
        assert num==320
