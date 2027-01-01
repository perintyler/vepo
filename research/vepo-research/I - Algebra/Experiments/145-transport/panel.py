from projection import project
from pathlib import Path
import json,subprocess
owner=Path.home()/'repos'/'vepo'
base='d6036f206787580a4b0f6d8548b43e1579589ecf'
ids=['7cb0269fbb749b0bd632e6eeb0a3ded05e0f870d467c401760ea9bf99094614c','edafa8d19f7f1fb5b003bb1373ffdf6ccc1445552f0f908348447a4db0ce6f84']
def direct(v,p):
    r=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert (r['delta_id'],r['path'])==(v,p) and type(r['executable']) is bool
    return r['content'].encode(),r['executable']
def run(delta):
    raw=subprocess.check_output(['vepo','diff',delta,'--stat']).decode()
    paths=sorted(line.split(' | ')[0].strip() for line in raw.splitlines() if ' | ' in line)
    assert all(p.startswith(('research/','crates/','scripts/')) for p in paths)
    views=project(delta,base,owner,paths)
    for p in paths:assert direct(delta,p)==views[p],p
    print(delta,len(paths),sum(len(s) for s,x in views.values()),sum(x for s,x in views.values()),flush=True)
    return views
a,b=map(run,ids)
assert len(a)==355 and len(b)==358 and a.items()<=b.items()
print(sorted(b.keys()-a.keys()))
