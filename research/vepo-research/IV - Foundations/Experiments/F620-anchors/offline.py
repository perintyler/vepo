from pathlib import Path
from anchor_audit import verify,request
from itertools import combinations
from collections import Counter
from functools import cache
import hashlib,re,json
D=Path(__file__).resolve().parents[1]/"F604-listings"
P=D.parent/"F574-shift"
refs=tuple(["d8206f57212fea1cdbdf2c89e49644ceb815d502a3ac37c5547538556dc519df","cbeb61b36d2810a2dd761a4edd0c50cd425a342b3068b0cc5db951299cef6671","e8621a9f541c29985d0952be6771b0356eb395ee08373a4e24bcb7ddd7e7b9f3","eff130ce739e5ab8aa765a6e160efd1e3fa92c1197a02b1d3e234288846fc7d9","aee01e23cc4f4185048baba833464a390fd3922121ea673d6136a797e5257d81","e2d7977a77ed11ee43c97a58c8a50834fbd2963cfeedb1abbe1f79fc0f609379","c6aaea289e6b30ca1661fea50c8fcfc3d2c4580fcab516c9ac12c6b3615c7bfb","b05a0940e9084628d15791cc205f093d52811671a7fa16f472ab958f69a7096e","a5b72af9cf9de0262daf3da8d8404d04566e2ddc07d6da04543efe14a954b9e6","77d9f14623a274940e42971d413a6298cd9035b1aabfc4300c09a58939fda1af","e75a4cc97bf289e8d9104cdfe6cc6953f8573699d267272d3e2b585f2bc55397"])
names=["moment_panel","signed_probe","pair_design","grid_filters","reuse_waves","chain_inspection","page_chains","page_deadline","page_cover","density_guard","chain_learner","portfolio_fit","team_inspection","tree_fit","change_point"]
paths=["research/foundations/test_"+n+".py" for n in names]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P/"EVIDENCE.sha256")=="32d37b14fa9983ee219ec1f9d87b2cec9a805b67e102a17875d545594c5c0afe"
for line in (P/"EVIDENCE.sha256").read_text().splitlines():
    h,f=line.split()
    assert sha(P/f)==h
assert sha(D/"EVIDENCE.sha256")=="d1298e6f7f0b8dd6af3470ebceb885b42aace693f92792601271e05891840f10"
for line in (D/"EVIDENCE.sha256").read_text().splitlines():
    h,f=line.split()
    assert sha(D/f)==h
old,new,points=[json.loads(f.read_text()) for f in (P/"old.json",P/"new.json",D/"points.json")]
units=11*500*4+111*(12*11*3+165+4*(248+27+50))+20000
assert units<=750000
assert sum(map(len,points.values()))==88
dirs={}
labels={p:[] for p in paths}
for i,r in enumerate(refs):
    h,*data=((P if i<7 else D)/f"R{i}.txt").read_text().splitlines()
    assert h==f"# {len(data)}/{len(data)} files (delta={r})"
    ls={x.removesuffix(" [Δ]") for x in data}
    assert len(ls)==len(data) and all(re.fullmatch(r"research/foundations/[A-Za-z0-9_.-]+",x) for x in ls)
    dirs[r]=ls
    obs=old.get(r,{})|new.get(r,{})
    assert not set(obs)&set(points[r])
    obs.update(points[r])
    for p in paths:
        assert obs[p] is (p in ls)
        labels[p].append(obs[p])
cuts={}
for p,v in labels.items():
    i,=[j for j in range(10) if v[j]!=v[j+1]]
    assert not v[0] and v[-1]
    cuts[p]=i
    assert v[1:-1].count(False)==i
print("transition indices",list(cuts.values()))
assert set(cuts.values())==set(range(10))
def legal(Y,v):
    values=[x for i,x in enumerate(Y) if i!=v]
    diff=0
    for a,b in zip(values,values[1:]):
        if diff&(a^b):return False
        diff|=a^b
    return v in (0,10) or diff==(1<<15)-1
base=[sum(1<<i for i,p in enumerate(paths) if labels[p][j]) for j in range(11)]
def key(i,j):
    if i==j or (abs(i-j)==1 and i not in (0,10)):return frozenset(range(11))
    if abs(i-j)==1:return frozenset([0,10])
    if abs(i-j)==2 and i not in (0,10):return frozenset([i,(i+j)//2])
    return frozenset()
allcases=[]
for i,j in [(0,0)]+[(i,j) for i in range(11) for j in range(11) if i!=j]:
    Y=base[:]
    Y[i]=base[j]
    supports=[v for v in range(11) if legal(Y,v)]
    variable=frozenset(supports if len(supports)>1 else ())
    assert variable==key(i,j),(i,j,variable,key(i,j))
    allcases.append((i,j,variable,dict(zip(refs,Y))))
scores={a:sum(v<=set(a) for i,j,v,_ in allcases if i!=j) for a in combinations(range(11),3)}
best=max(scores.values())
winner=min(a for a,x in scores.items() if x==best)
print("variable sets",Counter(tuple(sorted(v)) for i,j,v,_ in allcases if i!=j))
print("scores",sorted(Counter(scores.values()).items()),"winner",winner)
for a in [(0,1,2),(0,5,10),(3,4,5),winner]:
    q=request(refs,a)
    assert len(q)==27
    for i,j,v,y in allcases:
        flags=tuple(y[l]^y[r] for l,r in q)
        outcome=verify(refs,a,flags,labels=15,faults=1,max_work=248)
        assert outcome.status==("complete" if v<=set(a) else "open")
    print(a,scores[a])
print("units",units)
