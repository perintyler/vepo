from pathlib import Path
from fractions import Fraction as F
import re,json,hashlib
from density_guard import inspect,quote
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
units=729*400+24000
assert units<=750000
obs=json.loads((D/"labels.json").read_text())
assert set(obs)==set(refs)
dirs=[parse((D/f"R{i}.txt").read_text(),ref) for i,ref in enumerate(refs)]
for ref,d in zip(refs,dirs):
    assert set(obs[ref])==set(paths.values())
    for p,v in obs[ref].items():assert v is (p in d)
sites={(s,i) for i in range(8) for s in "AB"}
def positive(t):
    return any((s,i) in t and ("B",j) in t for s,i in sites if s=="A" for j in range(i+1))
def inspect_tape(i,j,d):
    t={(s,k) for (s,k),p in paths.items()
       for q in [i if s=="A" else j] if (p in dirs[q])!=(p in dirs[q+1])}
    assert positive(t)==(i>=j)
    seen=set()
    trace=[]
    def probe(batch):
        assert not seen.intersection(batch)
        seen.update(batch)
        trace.append((len(batch),positive(seen&t)))
        return tuple(s in t for s in batch)
    receipt=inspect(8,d,probe,budget=quote(8,d))
    assert set(receipt.acquired)==seen and len(trace)==receipt.batches
    if receipt.deferred:
        assert not positive(t&seen)
        # Retain only sites that can matter after a nonconflicting prefix.
        # Forced by an observed mark, or adjacent to another free site.
        free=sites-seen
        forced={s for s in free if positive((t&seen)|{s})}
        need=forced|{s for s in free-forced if any(
            positive((t&seen)|{s,v}) for v in free-forced)}
        assert need
        probe(sorted(need))
    if i>=j:assert positive(t&seen)
    else:assert not positive((t&seen)|(sites-seen))
    return tuple(trace),receipt.deferred
def aggregate(traces,k):
    hist=Counter()
    for rows in product(traces.values(),repeat=k):
        reads=0
        for wave in range(max(len(t) for t,_ in rows)):
            ready=[t[wave] for t,_ in rows if wave<len(t)]
            reads+=sum(n for n,hit in ready)
            hit=any(hit for n,hit in ready)
            if hit:break
        hist[reads,wave+1,hit]+=1
    assert sum(w for (_,_,h),w in hist.items() if h)==9**k-3**k
    print(k,sum(w*r for (r,_,_),w in hist.items()),max(r for r,_,_ in hist),
          max(b for _,b,_ in hist),sorted(hist.items()) if k==1 else "")
for d in (0,1,8):
    traces={(i,j):inspect_tape(i,j,d) for i,j in product(range(3),repeat=2)}
    print("d",d,"deferred",[p for p,(_,z) in traces.items() if z])
    print([sum(w for w,h in t) for t,z in traces.values()])
    aggregate(traces,1)
    aggregate(traces,3)
print("units",units)
