from pathlib import Path
from collections import defaultdict,Counter
from hashlib import sha256
from math import log2
from fractions import Fraction as Q
from itertools import combinations,product
from random import Random
import json,unittest
import information as info
import test_information

charged=0
def charge(n=1):
    global charged
    assert charged+n<=60000
    charged+=n
orig=info._partition
def partition(states,batch,table):
    charge()
    return orig(states,batch,table)
info._partition=partition
result=unittest.TestResult()
unittest.defaultTestLoader.loadTestsFromModule(test_information).run(result)
assert result.testsRun==4 and result.wasSuccessful(),(result.errors,result.failures)
exec(Path("INFORMATION.md").read_text().split(chr(96)*3+"python")[1].split(chr(96)*3)[0],{})
assert charged<15000
print("unit and example",charged,flush=True)
def simulate(root,table,i):
    node=root
    used=set()
    waves=0
    while node.batch:
        charge()
        assert not used.intersection(node.batch)
        used.update(node.batch)
        waves+=1
        node=node.follow(table[t][i] for t in node.batch)
        assert i in node.states
    return tuple(sorted(node.states)),len(used),waves

log=Path("../F10-native/final.log")
assert sha256(log.read_bytes()).hexdigest()=="2894ee27ac3e95dd335f5fde0292b80a7e06577b00fecf7e19a4d95139aa8643"
states=[0,1,2,4,8,16,32]
data=defaultdict(dict)
for line in log.read_text().splitlines():
    if not line.startswith("{"):continue
    row=json.loads(line)
    if row["n"]!=6 or row["bad"] not in states or row["arm"] not in ["fixed","named"]:continue
    for event in row["trace"]:
        charge()
        data[event["mask"]][row["bad"]]=event["faulty"]
assert set(data)=={3,5,7,24,40,56}
for binary in (False,True):
    table={str(m):[int(bool(values[s])) if binary else values[s] for s in states]
           for m,values in data.items()}
    for b,r in [(2,1),(2,2),(3,1),(3,2),(3,3),(4,1)]:
        root=info.optimize([1]*len(states),table,budget=b,waves=r)
        count=0
        for i in range(len(states)):
            leaf,calls,waves=simulate(root,table,i)
            assert calls<=b and waves<=r
            count+=calls
        assert root.expected_jobs==Q(count,len(states))
        assert (root.residual==1)==(not binary or b>=4 or b>=3 and r>=2)
        print("binary",binary,b,r,root.batch,round(root.information_bits,6),root.expected_jobs,charged,flush=True)

rng=Random(87)
def entropy(values):
    return sum(-(v/len(values))*log2(v/len(values)) for v in Counter(values).values())
for _ in range(80):
    n=6
    names="abcd"
    jobs={j:[rng.randrange(2) for i in range(n)] for j in names}
    w=[rng.randrange(1,5) for i in range(n)]
    Y=[rng.randrange(3) for i in range(n)]
    sample=[i for i in range(n) for j in range(w[i])]
    targets=[Y[i] for i in sample]
    def score(obs,cost):
        return (round(entropy(targets)+entropy(obs)-entropy(list(zip(obs,targets))),10),
                -Q(sum(cost),len(cost)))
    for r in (1,2):
        opt=info.optimize(w,jobs,target=Y,budget=2,waves=r)
        for i in range(n):
            leaf,calls,waves=simulate(opt,jobs,i)
            assert calls<=2 and waves<=r
        best=(0,0)
        for j in names:
            for x,y in product([None,*names],repeat=2):
                charge()
                if r==1 and x!=y:continue
                lab=[]
                costs=[]
                for i in sample:
                    a=jobs[j][i]
                    t=(x,y)[a]
                    lab.append((a,jobs[t][i] if t else None))
                    costs.append(1+(t is not None))
                best=max(best,score(lab,costs))
        assert best==(round(opt.information_bits,10),-opt.expected_jobs)
print("weighted",charged)

