import json
from pathlib import Path
E=Path(__file__).parent
def read(log):
    out={}
    for line in (E/log).read_text().splitlines():
        if line.startswith("kernel"):
            _,t,d=line.split()
            roots,sets,near,may=json.loads(d)
            out[t]=roots,sorted(sets),sorted(near),sorted(may)
    return out
a=read("first.log")
b=read("third.log")
for t in sorted(a.keys()&b.keys()):assert a[t]==b[t]
print("same",sorted(a.keys()&b.keys()))
for t,(roots,S,A,B) in {**a,**b}.items():
    print(t,'obligations',len(S),'singleton',sum(s.bit_count()==1 for s in S),'roots relevant',sum(any(r&s for s in S) for r in roots),'max',max(map(int.bit_count,S),default=0))
