from portfolio import optimize,check
from pathlib import Path
import json
folder=Path(__file__).parent
spec=json.loads((folder/'workflow.json').read_text())
program=optimize(spec)
print(check(spec,program),flush=True)
assert program==json.loads((folder/'program.json').read_text())
print(program["frontier"])
for edges in program["modes"]:
    paths={-1:1}
    for a,b in sorted(edges):
        paths[b]=paths.get(b,0)+paths.get(a,0)
    print("mode",len(edges),paths[len(spec["jobs"])-1])
from portfolio import select
for i in range(len(program["modes"])):
    first=select(spec,program,i,0)
    last=select(spec,program,i,first["mode_size"]-1)
    print("selection",i,first["work"],first["span"],last["work"],last["span"],flush=True)
