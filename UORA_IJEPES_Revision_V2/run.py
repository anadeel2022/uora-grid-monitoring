import csv,sys,subprocess,concurrent.futures,json
from pathlib import Path
exe=Path(sys.argv[1]).resolve()
Path('raw').mkdir(exist_ok=True)
def run(pair):
    r,arm=pair
    root='raw/'+r['name']+'_'+arm
    path=Path(root+'_summary.json')
    if path.exists() and json.loads(path.read_text())['arm']==arm:return
    cmd=[str(exe),'--out='+root,'--arm='+arm,'--radius=10']+['--'+a+'='+r[b] for a,b in zip('stations payload power seed scheduler timing trace'.split(),'n payload power seed rule timing trace'.split())]
    if r["group"]=="edge":cmd.append("--partialCoverage=1")
    with open(root+'.log','w') as f:
        rc=subprocess.run(cmd,stdout=f,stderr=f).returncode
    print(root,rc,flush=True)
    if rc==0:Path(root+'.log').unlink()
    return rc
jobs=[(r,a) for r in csv.DictReader(open(sys.argv[2] if len(sys.argv)>2 else 'plan.csv')) for a in 'AWN']
with concurrent.futures.ThreadPoolExecutor(int(sys.argv[3]) if len(sys.argv)>3 else 8) as p:
    results=list(p.map(run,jobs))
assert not any(results)
