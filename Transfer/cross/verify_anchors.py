"""Check four controls per feeder, against the main runs. Run from Transfer/."""
import sys, json, subprocess, pathlib, concurrent.futures, tempfile
from pathlib import Path
exe=Path(sys.argv[1]).resolve()
chosen=[j for j in json.load(open('jobs.json')) if j['seed'] in (3610003,3611003) and j['scheduler'] in ('rr','grid','cucb','age') and j['arm']=='A' and not 'shuffled' in j['out']]
assert len(chosen)==8
def verify(j):
    ref=Path(j['out'])
    with tempfile.TemporaryDirectory() as dest:
        run=dict(j,out=dest+'/branch')
        subprocess.run([str(exe)]+[f'--{k}={v}' for k,v in run.items()],check=True)
        suffixes=['events.csv','phy.csv','packets.csv','summary.json']
        if j['scheduler']=='cucb':suffixes.append('learning.csv')
        for suff in suffixes:assert Path(str(ref)+'_'+suff).read_bytes()==Path(dest+'/branch_'+suff).read_bytes()
    return len(suffixes)
with concurrent.futures.ThreadPoolExecutor(4) as p:print(sum(p.map(verify,chosen)),'matching outputs across eight replays')

