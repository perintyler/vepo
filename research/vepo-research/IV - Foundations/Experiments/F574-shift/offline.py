from pathlib import Path
from fractions import Fraction as F
import re,json,hashlib
from chain_learner import inspect,verify,loggers,candidates,learn,Opening
from page_chains import pack
from itertools import product
from collections import Counter
D=Path(__file__).parent
refs=["d8206f57212fea1cdbdf2c89e49644ceb815d502a3ac37c5547538556dc519df","cbeb61b36d2810a2dd761a4edd0c50cd425a342b3068b0cc5db951299cef6671","e8621a9f541c29985d0952be6771b0356eb395ee08373a4e24bcb7ddd7e7b9f3","eff130ce739e5ab8aa765a6e160efd1e3fa92c1197a02b1d3e234288846fc7d9","aee01e23cc4f4185048baba833464a390fd3922121ea673d6136a797e5257d81","e2d7977a77ed11ee43c97a58c8a50834fbd2963cfeedb1abbe1f79fc0f609379","c6aaea289e6b30ca1661fea50c8fcfc3d2c4580fcab516c9ac12c6b3615c7bfb"]
names=["moment_panel","signed_probe","pair_design","grid_filters","reuse_waves","chain_inspection","page_chains","page_deadline","page_cover","density_guard","chain_learner"]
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
units=36*12*500+90000
assert units<=750000
old=json.loads((D/"old.json").read_text())
fresh=json.loads((D/"new.json").read_text())
assert sum(map(len,old.values()))==64 and sum(map(len,fresh.values()))==90
dirs=[]
point=[]
for i,r in enumerate(refs):
    ls=parse((D/f"R{i}.txt").read_text(),r)
    obs=old.get(r,{})|fresh[r]
    assert set(obs)==set(paths.values())
    for p in obs:assert obs[p] is (p in ls)
    dirs.append(ls)
    point.append(obs)
def changes(s,h):
    return sum(1<<i for (t,i),path in paths.items()
               if s==t and ((path in dirs[h])!=(path in dirs[h+1])))
def run(f,x,y):
    def probe(batch):
        return tuple(bool(changes(s,x if s=="A" else y)>>i&1) for s,i in batch)
    log=inspect(f,probe,budget=15)
    cut,hit=verify(log)
    a,b=[{i for (t,i),p in paths.items() if t==s and point[h][p]!=point[h+1][p]}
         for s,h in zip("AB",(x,y))]
    if max(a)>=min(b):
        assert hit and hit[0] in a and hit[1] in b and hit[0]>=hit[1]
    else:assert max(a)<cut<=min(b)
    return log

pairs=list(product(range(6),repeat=2))
train=[t for t in pairs if max(t)<3]
test=[t for t in pairs if max(t)>=3]
assert len(train)==9 and len(test)==27
logs=[run(base,*t) for base in loggers(11) for t in train]
fit=learn(11,logs,max_scores=81)
print(fit)
fixed=Opening(11,1920,15)
scores={}
for f in candidates(11):
    costs={t:run(f,*t).reads for t in pairs}
    scores[f]=tuple(sum(costs[t] for t in subset) for subset in
                    (train,test,[t for t in test if t[0]>=3],[t for t in test if t[0]<3]))
    print(f,scores[f],max(costs.values()))
assert min((s[0],f) for f,s in scores.items())==(9*fit.mean,fit.opening)
print("hold-out comparator",min((s[1],f) for f,s in scores.items()))
print("vs fixed",tuple(x-y for x,y in zip(scores[fit.opening],scores[fixed])))
print("units",units)
