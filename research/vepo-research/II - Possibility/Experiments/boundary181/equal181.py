import json
from pathlib import Path
E=Path(__file__).parent
def read(p):
    out={}
    for line in p.read_text().splitlines():
        if line.startswith('kernel'):
            _,t,data=line.split()
            roots,S,A,B=json.loads(data)
            out[t]=roots,sorted(S),sorted(A),sorted(B)
    return out
ref=read(E.parent/'detect180'/'third.log')
observed=read(E/'first.log')
for t in sorted(ref.keys()&observed.keys()):assert ref[t]==observed[t]
print('equal',sorted(ref.keys()&observed.keys()))
for t,(roots,S,A,B) in observed.items():
    print(t,len(S),sorted(map(int.bit_count,S)),sum(any(x&r for x in S) for r in roots))
