from diagram import *
import json,math
from pathlib import Path
base=Path(__file__).resolve().parent.parent
d,boxes,costs,keys=json.loads((base/'minimax59/public.json').read_bytes())
R=json.loads(next(x[9:] for x in (base/'support63/result.txt').read_text().splitlines() if x.startswith('retained ')))
keys=set(map(tuple,keys))
files={}
for p,m in R.items():
    low=min(c for i,c in enumerate(costs[p]) if m>>i&1)
    free=[]; paid=[]
    for i,c in enumerate(costs[p]):
        if m>>i&1: (paid if (p,1<<i) in keys else free).append(c-low)
    if paid: files[p]=sorted(free),sorted(paid)
    else: assert free==[0]
def orders():
    return [sorted(files),sorted(files,key=lambda p:(-len(files[p][1]),p)),sorted(files,key=lambda p:(len(files[p][1]),p))]
if __name__=='__main__':
    print(len(files),sum(len(q) for f,q in files.values()),math.prod(len(q)+1 for f,q in files.values()))
    i=int(sys.argv[1])
    o=orders()[i]
    w=Counter()
    try:
        print(solve([files[p] for p in o],20,10**12,2,w))
    finally: print(w)
