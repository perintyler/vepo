"""Replay public archived tables only. No archived code is imported."""
import json
import sys
from pathlib import Path
from itertools import product
from hashlib import sha256
from collections import Counter

raw = (Path(sys.argv[1])/"space/final/evidence.json").read_bytes()
assert sha256(raw).hexdigest() == "e00b827fd1f3712fbd5da406ad52cb913a10dc35a8045c61c6ff02cb62a17990"
data = json.loads(raw)
assert data["mask_bits"] == {name:1<<i for i,name in enumerate(
    "modern legacy producer producer_alias consumer repair adapter telemetry".split())}
rows = data["oracle_rows"]
assert sorted(row["mask"] for row in rows)==list(range(256))
levels = ["pass","unknown","fail"]
def scopes(u):
    h,p,c,r,a,t = u
    return (h,p,c,r),(h,a),(c,t)

source, legal, collapsed = {}, {}, {}
for row in rows:
    x = row["mask"]
    if x & 3 == 3:
        assert row["conflicts"] and row["outcome"]=="conflict" and not row["verdicts"]
        continue
    assert not row["conflicts"]
    u = (x & 3, int(bool(x&12)), x>>4&1, x>>5&1, x>>6&1, x>>7&1)
    facts = {k:("off","on")[b] for k,b in zip("producer consumer repair adapter telemetry".split(),u[1:])}
    facts["wire"] = ["v1","v2","legacy"][u[0]]
    assert row["facts"] == facts
    v = tuple(levels.index(row["verdicts"][field]) for field in
              ("wire_compatibility","adapter_requirement","telemetry_feed"))
    assert levels[max(v)]==row["outcome"]
    assert source.setdefault(u,v)==v
    legal[x] = v
    assert collapsed.setdefault((x & ~12) | (4 if x&12 else 0),v)==v
assert len(legal)==192 and len(source)==len(collapsed)==96
print("archive",data["git_base"],data["vepo_version"],"masks",len(rows),"legal",len(legal),"source",len(source))
print("outcomes",sorted(Counter(row["outcome"] for row in rows).items()))

def degrees(table):
    coeff = {x:[int(v[0]==2),int(max(v)==2),int(max(v)==1),int(max(v)==0)] if v else [0]*4
             for x,v in table.items()}
    for j in range(8):
        for x,y in coeff.items():
            if (x>>j)&1:
                coeff[x]=[a-b for a,b in zip(y,coeff[x^(1<<j)])]
    return [max(x.bit_count() for x,c in coeff.items() if c[j]) for j in range(4)]
for key,table in [('legal',legal),('merged',collapsed),('zero-filled',{x:legal.get(x) for x in range(256)})]:
    print(key,'degrees',degrees(table))
assert degrees(legal)==[5,5,6,6] and degrees(collapsed)==[4,4,5,5]

core = list(product(range(3),[0,1],[0,1],[0,1]))
named = [s+(s[1],s[3]) for s in core]
dictionaries = [{} for _ in range(3)]
for u in named:
    for i,key in enumerate(scopes(u)):
        assert dictionaries[i].setdefault(key,source[u][i])==source[u][i]
assert all(tuple(d[k] for d,k in zip(dictionaries,scopes(u)))==v for u,v in source.items())
def hist(u):
    return [source[u].count(i) for i in range(3)]
refs = [s+(0,0) for s in core]
anchor_a = [(h,0,0,0,1,0) for h in range(3)]
anchor_t = [(0,0,c,0,0,1) for c in range(2)]
cache = {u: hist(u) for u in refs+anchor_a+anchor_t}
for u in source:
    h,p,c,r,a,t = u
    alpha = anchor_a[h]
    beta = anchor_t[c]
    recovered = [cache[u[:4]+(0,0)][i] + a*(cache[alpha][i]-cache[alpha[:4]+(0,0)][i])
                 + t*(cache[beta][i]-cache[beta[:4]+(0,0)][i]) for i in range(3)]
    assert recovered == hist(u)
print("named",len(named),"entries",list(map(len,dictionaries)),"histogram",len(cache),"matched",len(source))
# Producer alias mutation outside the asserted schema.
x = 8
assert legal[x] == legal[4] and levels[max(legal[x])] == "pass"
changed = dict(legal)
changed[x] = (2,0,0)
assert changed[4] != changed[x]
print("alias mutation",x,"differs from",4)
