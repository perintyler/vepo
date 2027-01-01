from fractions import Fraction as Q
from itertools import combinations, combinations_with_replacement, product
from math import comb
from pathlib import Path
from signals import certificate, bounds
from test_signals import verify
import json, hashlib

if not __debug__: raise RuntimeError
log=Path(__file__).resolve().parent.parent/"F10-native"/"final.log"
print("log",hashlib.sha256(log.read_bytes()).hexdigest())
rows=[json.loads(line) for line in log.read_text().splitlines() if line.startswith("{")]
matched=[r for r in rows if r['n']==6 and r['arm']=='adaptive' and r['bad'].bit_count()<=1]
assert sorted(r['bad'] for r in matched)==[0,1,2,4,8,16,32]
assert all(r['trace'][0]['mask']==7 for r in matched)
for project in [bool,int]:
    labels=[project(r['trace'][0]['faulty']) for r in matched]
    channel=[[int(x==z) for z in sorted(set(labels))] for x in labels]
    assert verify(channel,1,2)==Q(len(set(labels)),2)
    print("trace",list(map(int,labels)),verify(channel,1,2))

num=gaps=0
for n in range(1,4):
    rows=[tuple(Q(a,2) for a in x) for x in product(range(3),repeat=n) if sum(x)==2]
    for channel in combinations_with_replacement(rows,3):
        for m,h in ((1,1),(1,2),(2,3),(2,4),(2,6)):
            f=verify(channel,m,h)
            num+=1
            L,add,cap=bounds(channel,m,h)
            if f>add: gaps+=1
            if h==m: assert f==L
            if h>=m*n: assert f==1
print("checked",num,"strict",gaps)

# Realize every LP term independently by averaging over winners.
# In the selected optimum both a best blind and a best informed action
# are recomputed without using the recommended allocation.
for n in (3,4):
    edges=list(combinations(range(n),2))
    channel=[[Q(int(i in e),2) for i in range(n)] for e in edges]
    for m,h in ((1,2),(2,3),(2,4)):
        f,x,y=certificate(channel,m,h)
        scenarios=[]
        for mask,d in x.items():
            active=[i for i in range(n) if mask>>i&1]
            world=max(range(len(channel)),key=lambda j:sum(channel[j][i] for i in active))
            for positions in product(range(m),repeat=len(active)):
                winners=sum(1<<(i*m+p) for i,p in zip(active,positions))
                scenarios.append((world,d/(m**len(active)),winners))
        def actions(size):
            return [sum(1<<i for i in a) for a in combinations(range(n*m), min(n*m,size))]
        baseline=max(sum(mass for w,mass,g in scenarios if g&a) for a in actions(h))
        informed=sum(max(sum(mass*channel[w][i] for w,mass,g in scenarios if g&a)
                         for a in actions(m)) for i in range(n))
        assert baseline==1 and informed==f
        print("edge",n,m,h,"scenarios",len(scenarios),"factor",informed)
for n in (4,8,64,1024):
    d=n//2
    print("finite L2 m1 h2",n,1/(1-Q(comb(n-2,d),comb(n,d))))
