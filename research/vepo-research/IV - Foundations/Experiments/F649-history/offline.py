from pathlib import Path
from collections import Counter
import json,hashlib
from two_change import schedule,decode
D=Path(__file__).resolve().parent
units=50000+38*500*3+73*(4416+67*3+38*4+300)
assert units<=800000
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(D/"INPUTS.sha256")=="cb294dc2d7242b15d30343a32eb25d7d60fc7c37ce333f80d79eea9be159d96e"
for line in (D/"INPUTS.sha256").read_text().splitlines():
    h,f=line.split()
    assert sha(D/f)==h
refs=json.loads((D/"refs.json").read_text())
paths=["research/foundations/"+p for i,p,x in refs]
h=tuple(x for i,p,x in refs)
assert len(h)==38 and len(set(paths))==38
observations=[]
checks=[]
for i,delta in enumerate(h):
    header,*data=(D/f"R{i}.txt").read_text().splitlines()
    assert len(data)<=500 and header==f"# {len(data)}/{len(data)} files (delta={delta})"
    names={s.removesuffix(" [Δ]") for s in data}
    assert len(names)==len(data)
    checks.extend([[delta,p,p in names] for p in paths[i:i+2]])
    present=[int(p in names) for p in paths]
    assert present==[int(j<=i) for j in range(38)],(i,present)
    staging=[int(present[j] and not present[j+3]) for j in range(1,35,2)]
    observations.append(sum(x<<q for q,x in enumerate(present+staging)))
assert checks==json.loads((D/"points.json").read_text())
waves=schedule(h,max_pairs=67)
assert len(waves)==4 and sum(map(len,waves))==67
assert all(len(set().union(*w))==len(w)*2 for w in waves)
print("labels",38,17,"wave widths",list(map(len,waves)),"endpoints",len(set().union(*(e for w in waves for e in w))))
def gaps(y):return tuple(a^b for a,b in zip(y,y[1:]))
def trial(y,errors):
    m=dict(zip(h,y))
    replies=tuple(tuple(m[a]^m[b]^(((1<<55)-1) if (a,b) in errors else 0) for a,b in w) for w in waves)
    return decode(h,replies,labels=55,max_work=4416)
for E in [()]+list(waves):
    got=trial(observations,E)
    assert got.gap_masks==gaps(observations) and got.discrepancies==E
for lag in (1,2):
    stats=Counter()
    for i in range(1,35):
        y=observations.copy()
        y[i]=observations[i+lag]
        got=trial(y,())
        if not got:stats["reject"]+=1
        elif got.gap_masks==gaps(y):
            assert not got.discrepancies
            stats["copied"]+=1
        elif got.gap_masks==gaps(observations):stats["true"]+=1
        else:stats["other"]+=1
    print("lag",lag,sorted(stats.items()))
    if lag==1:assert stats["copied"]==34
print("units",units)
