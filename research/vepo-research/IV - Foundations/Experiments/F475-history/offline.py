import json
from itertools import combinations
from collections import Counter
from pathlib import Path
from random import Random
from revision_layout import RevisionLayout
here=Path(__file__).resolve().parent.parent/'F446-drift'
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

here=here.parent/'F475-history'
all_inputs=json.loads((here/'input.json').read_text())
log=json.loads((here/'saved.json').read_text())
assert len(log)==66 and all_inputs[:10]==inputs
current=log[0][1]
fresh={(i,d,p):(e,h) for i,d,p,e,h in log}
assert len(fresh)==63
for i,b,a,ps in inputs:
    for p in ps:assert fresh[i,current,p]==ids[i,head,p]
last=head
for i,b,a,ps in all_inputs[10:]:
    assert b==last
    for p in ps:
        assert fresh[i,b,p]==(False,None)
        assert fresh[i,a,p]==fresh[i,current,p] and fresh[i,current,p][0]
    paths+=ps
    last=a
assert last==current=='4213655a78c704761a3a3e515ec03479850664165a062eb55b36bf2ae8b0e48d' and len(set(paths))==42
assert all(paths[x].endswith('.py') for x in (27,28))
units=0
def charge():
    global units
    assert units<750000
    units+=1
layout=RevisionLayout()
for n in range(3,15):
    if n!=3:layout.append()
    if n<10:continue
    view=layout.snapshot()
    triples=[frozenset(range(3*i,3*i+3)) for i in range(n)]
    assert all(len({x//3 for x in row})==len(row) for row in (*view.groups,*view.pairs))
    def cost(active):
        charge()
        state=tuple(int(i in active) for i in range(3*n))
        counts=tuple(sum(state[x] for x in row) for row in view.groups)
        plan=view.plan(counts)
        assert set(plan.pairs)<=set(view.pairs)
        first=tuple(state[a]^state[b] for a,b in plan.pairs)
        second=tuple(state[x] for x in plan.sites(first))
        assert plan.decode(first,second)==state
        return len(first)+len(second)
    def replay(events):
        v=0
        for a in range(len(events)):
            active=set()
            for e in events[a:]:
                active.update(e)
                v+=cost(active)
        return v
    def extra(a,b,pair=()):
        charge()
        selected=set(range(3*a,3*b))|set(pair)
        total=0
        for block in view.blocks:
            k=sum(0<len(selected.intersection(view.groups[g]))<3 for g in block)
            total+=2*k-int(k>=3)
        return total
    base=replay(triples)
    target=(5*n*(2*n+1)//3+4,(10*n*n+16*n-8)//3,(10*n*n+21*n-22)//3+4)[n%3]
    costs={}
    signs=Counter()
    for i in range(1,n+1):
        for P in combinations(sorted(triples[i-1]),2):
            for k in range(i,n+1):
                dup=sum(extra(a,k) for a in range(k))+sum(extra(k,b) for b in range(k+1,n+1))
                diffs=[extra(a,b,P)-extra(a,b) for a in range(i,k+1) for b in range(k,n+1)]
                signs.update(diffs)
                v=replay(triples[:k]+[P]+triples[k:])
                assert v==base+dup+sum(diffs)
                if k==i==n:assert v==target
                costs[i,P,k]=v
    actual=[costs[10,P,10] for P in combinations((27,28,29),2)]
    print(n,'base end actual and relabels',base,target,actual,'range',min(costs.values()),max(costs.values()),
          'deltas',sorted(signs.items()),'positions',len(costs))
print('charged incl replay',2*units)
