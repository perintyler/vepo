from pathlib import Path
from ast import literal_eval
from fractions import Fraction
from itertools import combinations
import hashlib,json
from tree_fit import fit
from team_inspection import inspect
D=Path(__file__).resolve().parents[1]/"F574-shift"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(D/"EVIDENCE.sha256")=="32d37b14fa9983ee219ec1f9d87b2cec9a805b67e102a17875d545594c5c0afe"
for line in (D/"EVIDENCE.sha256").read_text().splitlines():
    h,f=line.split()
    assert sha(D/f)==h
def value(key):
    line,=[s for s in (D/"offline.py").read_text().splitlines() if s.startswith(key+"=")]
    return literal_eval(line.split("=",1)[1])
refs=value("refs")
names=value("names")
old,new=[json.loads((D/f).read_text()) for f in ("old.json","new.json")]
def data(i,r):
    obs=old.get(r,{})|new[r]
    header,*lines=(D/f"R{i}.txt").read_text().splitlines()
    assert r in header
    paths={s.removesuffix(" [Δ]") for s in lines}
    assert all(v is (p in paths) for p,v in obs.items())
    return sum(1<<j for j,name in enumerate(names) if obs["research/foundations/test_"+name+".py"])
m=11
v=[data(i,r) for i,r in enumerate(refs)]
print("presence",v)
assert len(v)==7 and len(names)==m
# c<=6 implies charge per vertex <= 448/6. All tables plus
# brute row checks plus inspector input bits plus 4 candidate checks per row.
units=12*24576+72*822+52*(2048+21*(176+4))+20000
assert units<=750000
parents={"path":(0,)+tuple(range(10)), "star":(0,)*11,
         "heap":(0,)+tuple((i-1)//2 for i in range(1,11))}
for lag in (0,1,2,3):
    rows=tuple(v[i]^v[j] for i,j in combinations(range(7),2)
               if (j-i>=lag if lag else j-i==1))
    print("lags",lag,rows)
    opt=min(Fraction(s.bit_count(),m)+Fraction(5*sum(not r&s for r in rows),len(rows)) for s in range(2048))
    print("opt",opt)
    records=[]
    for name,parent in parents.items():
        prev=None
        for b in (1,2,3,4,5,6,11):
            a=fit(parent,rows,cap=b,max_work=24576 if b==11 else 822)
            assert a.lower<=opt<=a.cost
            if b==11:assert a.lower==a.cost
            reads=0
            for r in rows:
                def probe(batch):
                    return tuple((s=="B" and i==0) or (s=="A" and i==4 and bool(r>>h&1))
                                 for h,s,i in batch)
                rec=inspect(m,a.early,probe,budget=11*m)
                assert (rec.witness is None)==(r==0)
                reads+=rec.reads
            assert Fraction(reads,len(rows)*m)==5+a.cost
            print(name,b,a.work,a.crossing,a.lower,a.cost,reads,a.early,
                  "worse" if prev and prev.cost<a.cost else "")
            prev=a
            records.append((a,name,b))
    print("fewer crossings yet worse",next(((s,b,t,c) for a,s,b in records for d,t,c in records
                                          if a.crossing<d.crossing and a.cost>d.cost),None))
print("units",units)
