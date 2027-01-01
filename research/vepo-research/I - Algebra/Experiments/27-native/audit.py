from pathlib import Path
from ast import literal_eval
from itertools import product
folder=Path(__file__).resolve().parent
rust=(folder/'replay.txt').read_text().splitlines()
python=(folder/'gated.txt').read_text().splitlines()[1:]
assert len(python)==len(rust)==9
total=0
for p,r in zip(python,rust):
    name,rest=p.split(' ',1)
    wt,counts=rest.split(') ',1)
    counts=literal_eval(counts)
    order,a,b,n,base,new,gain=map(int,r.split())
    assert literal_eval(wt+')')==(a,b)
    assert ['natural','reverse','sorted'][order]==name
    assert n==106 and (base,new,gain)==(counts['base'],counts['0'],counts.get('gain0',0))
    total+=n
print(len(rust),total)
