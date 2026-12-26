"""Optional regression. Recreate 8 archived runs or verify existing files by digest."""
from pathlib import Path
import hashlib, subprocess, sys
import pandas as pd
from run import plan
out=Path('regression')
out.mkdir(exist_ok=True)
base=Path('reference/regression.csv')
results=[]
assert __debug__
for a in plan():
    if a['scenarioIndex']!=0 or not (a['out'].startswith('raw/onoff_') or a['out'].startswith('raw/mixed_')):continue
    g=a['stations']==32
    rule=a['scheduler'];arm=a['arm']
    stem=('grid' if g else '')+rule+arm
    a.update(out=str(out/stem),mixedBytes=0,radius=10 if g else 2)
    if len(sys.argv)>1 and sys.argv[1]!='--create':
        subprocess.run([Path(sys.argv[1]).resolve()]+[f'--{k}={v}' for k,v in a.items()],check=True)
    for suffix in ['packets.csv','phy.csv','events.csv','summary.json']:
        name=stem+'_'+suffix
        digest=hashlib.sha256((out/name).read_bytes()).hexdigest()
        if '--create' in sys.argv:
            old='reference/raw/'+('core' if g else 'onoff2')+f'_0_{rule}_{arm}_'
            assert (out/name).read_bytes()==Path(old+suffix).read_bytes()
        results.append([name,digest])
df=pd.DataFrame(results,columns=['file','expected_sha256'])
assert len(df)==32
if '--create' in sys.argv:df.to_csv(base,index=False)
assert df.equals(pd.read_csv(base))
print('8 archived runs, 32 files matched reference digests.')

