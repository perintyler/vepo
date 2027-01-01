import json
from itertools import combinations
from collections import Counter
from pathlib import Path
from random import Random
from change_plan import ChangePlan
from edit_index import EditIndex,Unavailable
here=Path(__file__).resolve().parent
current=json.loads((here/'current.json').read_text())
here=here.parent/'F446-drift'
inputs=json.loads((here/'input.json').read_text())
assert inputs[:-2]==json.loads((here.parent/'F435-replay/input.json').read_text())
rows=json.loads((here/'saved.json').read_text())
assert len(rows)==42
head=rows[0][1]
for name in ('F435-replay','F421-revisions'):
    rows+=json.loads((here.parent/name/'saved.json').read_text())
ids={(i,d,p):(e,h) for i,d,p,e,h in rows}
assert len(ids)==129
history=[]
paths=[]
for i,b,a,ps in inputs:
    assert not history or b==history[-1][0]
    history.append((a,ps))
    for p in ps:
        assert ids[i,b,p]==(False,None)
        assert ids[i,a,p][0] and ids[i,head,p][0]
        assert (ids[i,a,p]!=ids[i,head,p])==(i==444 and p.endswith('.py'))
        paths.append(p)
assert len(set(paths))==30
history.append((head,paths[-3:-1]))
assert len(current)==30 and {p for _,_,p,_,_ in current}==set(paths)
for i,d,p,e,h in current:
    assert d=='6b86ffcdbaa51e2f7e6e84919d50ef0cf2e6052afebc97fd15d5ce75c8d02dce' and ids[i,head,p]==(e,h)
units=0
def charge(n):
    global units
    assert units+n<=750000
    units+=n


edges=tuple((i,5+(i+j)%5) for i in range(5) for j in range(3))
pairs=tuple((3*u+j,3*v+j) for (u,v),j in zip(edges,list(range(3))*5))
assert sorted(x for p in pairs for x in p)==list(range(30))
# Enumerate the kernel by eliminating columns of the binary incidence matrix.
basis={}
flips=[0]
for (u,v),(a,b) in zip(edges,pairs):
    col=(1<<u)|(1<<v)
    bits=(1<<a)|(1<<b)
    while col and col.bit_length() in basis:
        c,d=basis[col.bit_length()]
        col ^= c
        bits ^= d
    if col:
        basis[col.bit_length()]=(col,bits)
    else:
        flips += [x^bits for x in flips]
assert len(set(flips))==64

def counts(x):
    return tuple((x>>(3*i)&7).bit_count() for i in range(10))
def reports(c):
    return tuple(0 if not a else 2-a%2 for a in c)

def trial(name,order):
    old=Counter()
    data=Counter()
    histogram=Counter()
    for start in range(11):
        index=EditIndex(10)
        x=0
        for _,event in history[start:]:
            charge(500)
            for path in event:
                s=order.index(path)
                if not x>>s&1:
                    x|=1<<s
                    index.transition(s,now_changed=True)
            c=counts(x)
            r=reports(c)
            assert r==index.first_batch()
            try:
                assert index.recover()==tuple(i for i in range(30) if x>>i&1)
                old['accepted']+=1
            except Unavailable as error:
                old[str(error)]+=1
            states=[counts(x^y) for y in flips]
            t=sum(reports(z)==r for z in states)
            f=sum(z==c for z in states)
            assert t>=f>=1
            truth=tuple((x>>a&1,x>>b&1) for a,b in pairs)
            parity=tuple(a^b for a,b in truth)
            plan=ChangePlan(edges,c,parity)
            assert plan.decode(tuple(truth[i][0] for i in plan.probes))==truth
            assert plan.variable==tuple(i for i,(a,b) in enumerate(pairs)
                if any(y>>a&1 and z==c for y,z in zip(flips,states)))
            k=len(plan.probes)
            assert (k>0)==(f>1) and k>=(f-1).bit_length()
            histogram[k]+=1
            q=sum(0<c[u]<3 or 0<c[v]<3 for u,v in edges)
            data.update(dict(ternary=int(t>1),exact=int(f>1),loss=int(t>f),
                             budget=int(q>10),parities=q,probes=k,slack=k-(f-1).bit_length()))
    if name=='chronological':
        assert data['ternary']==12 and data['exact']==0
    print(name,old['accepted'],old['active groups contain a cycle'],*data.values(),sorted(histogram.items()))
    return data

print('order accepted cyclic ternary exact loss over10 parities probes slack histogram')
for name,order in [('chronological',paths),('role',sorted(paths,key=lambda p:paths.index(p)%3)),
                   ('lexical',sorted(paths))]:
    trial(name,order)
rng=Random(446)
total=Counter()
for i in range(16): total.update(trial(i,rng.sample(paths,30)))
print('seeded total',total)
print('charged incl replay',2*units)
