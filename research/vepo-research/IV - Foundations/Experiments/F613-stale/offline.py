from pathlib import Path
from snapshot_panel import build,diagnose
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
# Each true signature can vary at at most two incident comparisons on one faulty site.
units=11*500*4+2*(144*114+10*(1+3*11)*(100+11*10)+111*15*(9+11*4))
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
for robust in (False,True):
    demands=tuple((i,j,min(j-i,11-j+i) if robust else 1) for i in range(10) for j in range(i+1,10))
    panel=build(refs,demands,max_work=144*114)
    print("robust",robust,panel.edges)
    ideals=[sum(1<<k for k,(x,y) in enumerate(panel.edges) if x<=i<y) for i in range(10)]
    touched=[sum(1<<k for k,e in enumerate(panel.edges) if i in e) for i in range(11)]
    assert max(v.bit_count() for v in touched)<=2
    @cache
    def decode(obs):
        flags=tuple(bool(obs>>k&1) for k in range(len(panel.edges)))
        raw=diagnose(panel,flags,faults=1,max_work=100)
        per=tuple(frozenset(i for i,v in enumerate(ideals) if not (v^obs)&~bad) for bad in touched)
        assert frozenset(raw)==frozenset().union(*per)
        if robust:assert all(min(abs(i-j),11-abs(i-j))<=2 for i in raw for j in raw)
        return raw,per
    summary={k:Counter() for k in ("adjacent","distant","clean")}
    for target,donor in [(0,0)]+[(i,j) for i in range(11) for j in range(11) if i!=j]:
        dist=abs(target-donor)
        stats=summary["clean" if not dist else "distant" if dist>1 else "adjacent"]
        def read(p,i):return labels[p][donor if i==target else i]
        candidates=[]
        for p in paths:
            obs=sum(1<<k for k,(x,y) in enumerate(panel.edges) if read(p,x)!=read(p,y))
            candidates.append(decode(obs))
        common=[i for i in range(11) if all(per[i] for raw,per in candidates)]
        assert target in common
        stats["scenarios"]+=1
        stats["sum_supports"]+=len(common)
        stats["unique_support"]+=len(common)==1
        improved=False
        for p,(raw,per) in zip(paths,candidates):
            joint=frozenset().union(*(per[i] for i in common))
            assert cuts[p] in joint and joint<=set(raw)
            stats["local_exact"]+=len(raw)==1
            stats["joint_exact"]+=len(joint)==1
            stats["local_count"]+=len(raw)
            stats["joint_count"]+=len(joint)
            improved|=len(joint)<len(raw)
        stats["improved"]+=int(improved)
    for k,v in summary.items():print(k,dict(v))
print("units",units)
