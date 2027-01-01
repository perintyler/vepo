from pathlib import Path
from projection import project
from initial import project as reference
import subprocess
base='d6036f206787580a4b0f6d8548b43e1579589ecf'
delta='edafa8d19f7f1fb5b003bb1373ffdf6ccc1445552f0f908348447a4db0ce6f84'
paths=sorted(line.split(' | ')[0].strip() for line in subprocess.check_output(['vepo','diff',delta,'--stat']).decode().splitlines() if ' | ' in line)
assert len(paths)==358
x=project(delta,base,Path.home()/'repos'/'vepo',paths)
y=reference(delta,base,Path.home()/'repos'/'vepo',paths)
assert x==y
dirs=[p.split('/')[:i] for p in paths for i in range(len(p.split('/')))]
print(delta,len(x),sum(len(s) for s,e in x.values()),len(dirs),len(set(map(tuple,dirs))))
