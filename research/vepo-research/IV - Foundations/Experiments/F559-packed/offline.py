from pathlib import Path
from fractions import Fraction as F
import re,json,hashlib
from page_deadline import inspect,quote
from page_chains import pack
from itertools import product
from collections import Counter
D=Path(__file__).parent
refs=["d8206f57212fea1cdbdf2c89e49644ceb815d502a3ac37c5547538556dc519df","cbeb61b36d2810a2dd761a4edd0c50cd425a342b3068b0cc5db951299cef6671","e8621a9f541c29985d0952be6771b0356eb395ee08373a4e24bcb7ddd7e7b9f3","eff130ce739e5ab8aa765a6e160efd1e3fa92c1197a02b1d3e234288846fc7d9"]
names="moment_panel signed_probe pair_design grid_filters reuse_waves chain_inspection page_chains page_deadline".split()
paths={(side,i):"research/foundations/"+("test_" if side=="A" else "")+p+".py"
       for side in "AB" for i,p in enumerate(names)}
def parse(data,ref):
    header,*lines=data.splitlines()
    m=re.fullmatch(r"# ([0-9]+)/([0-9]+) files \(delta=([a-f0-9]{64})\)",header)
    if not m or m[3]!=ref or int(m[1])!=int(m[2]) or len(lines)!=int(m[1]):
        raise ValueError("stale or truncated")
    found={s.removesuffix(" [Δ]") for s in lines}
    if len(found)!=len(lines) or not all(re.fullmatch(r"research/foundations/[A-Za-z0-9_.-]+",s) for s in found):
        raise ValueError("ambiguous listing")
    return found
units=3*730*300+24000
assert units<=750000
obs=json.loads((D/"labels.json").read_text())
assert set(obs)==set(refs)
dirs=[parse((D/f"R{i}.txt").read_text(),ref) for i,ref in enumerate(refs)]
for ref,d in zip(refs,dirs):
    assert set(obs[ref])==set(paths.values())
    for p,v in obs[ref].items():assert v is (p in d)
lengths=(8,8,8)
layout=pack(lengths,3)
assert len(layout.pages)==16 and all(len(row)==3 for row in layout.pages)
def encode(marked):
    return bytes(sum(1<<i for i,v in enumerate(row) if v in marked) for row in layout.pages)
def run(data,r,expected):
    seen={}
    steps=[]
    def fetch(batch):
        steps.append(tuple(p for p,row in batch))
        reply={}
        for p,row in batch:
            assert row==layout.pages[p] and p not in seen
            byte=data[p]
            assert byte<8
            seen[p]=byte
            reply[p]=tuple(bool(byte>>i&1) for i in range(3))
        return reply
    budget=quote(lengths,3,r)
    out=inspect(lengths,3,r,fetch,budget=budget.limit)
    assert out.acquired==tuple(seen) and len(steps)==out.batches<=r
    assert len(seen)<=budget.limit
    if expected:assert out.witness in expected
    else:assert out.witness is None
    return len(seen),tuple(steps)
stats={r:Counter() for r in (1,2,3)}
fingerprints=set()
unions=set()
positives=0
for choices in product(range(3),repeat=6):
    changed=set()
    point=set()
    for h in range(3):
        for (side,i),p in paths.items():
            j=choices[h+3*(side=="B")]
            if (p in dirs[j])!=(p in dirs[j+1]):changed.add((h,side,i))
            if obs[refs[j]][p]!=obs[refs[j+1]][p]:point.add((h,side,i))
    assert changed==point
    expected={(h,i,j) for h in range(3) for i in range(8) for j in range(i+1)
              if (h,"A",i) in point and (h,"B",j) in point}
    assert bool(expected)==any(a>=b for a,b in zip(choices[:3],choices[3:]))
    positives+=bool(expected)
    data=encode(changed)
    fingerprints.add(data)
    unions.add(frozenset((h,i) for h,s,i in changed))
    for r,stat in stats.items():
        n,trace=run(data,r,expected)
        stat[bool(expected),n,len(trace)]+=1
assert (positives,len(fingerprints),len(unions))==(702,729,216)
print(positives,len(fingerprints),len(unions))
control=encode({(h,"A",hi-1) for h,(_,hi) in enumerate(layout.middle)})
for r,stat in stats.items():
    p=quote(lengths,3,r)
    print(r,p,sorted(stat.items()))
    print("mean",F(sum(k[1]*w for k,w in stat.items()),729),"control",run(control,r,set()))
assert run(control,3,set())[0]==11
print("units",units)
