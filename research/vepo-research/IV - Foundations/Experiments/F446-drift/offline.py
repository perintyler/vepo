import json
from itertools import combinations
from collections import Counter
from pathlib import Path
from random import Random
from full_triples import full_triples
from edit_index import EditIndex,ReadPlan
here=Path(__file__).resolve().parent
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
units=0
def charge(n):
    global units
    assert units+n<=750000
    units+=n

def trial(order,windows):
    charge(500)
    groups=[tuple(order.index(p) for p in ps) for _,ps in history]
    peers={x:set(g)-{x} for g in groups[:-1] for x in g}
    batches=[]
    def query(qs):
        batches.append(len(qs))
        return tuple(any(y in pool for y in peers[q.site] for pool in q.pools) for q in qs)
    plan=full_triples(30,query)
    def resources(x):
        g,j=divmod(plan.slots[x],10)
        return g,((g if g<15 else (g-15-j)%15),j)
    def safe(g):
        return all(len(set(z))==len(g) for z in zip(*map(resources,g)))
    assert all(safe(g) for g in groups)
    displaced=sum(x%3!=c for x,c in enumerate(plan.lanes))
    if windows:
        reads=Counter()
        for start in range(len(groups)):
            index=EditIndex(30)
            active=set()
            for group in groups[start:]:
                charge(180)
                # Each path changes away from the window baseline only once.
                for x in group:
                    slot=plan.slots[x]
                    if slot not in active:
                        active.add(slot)
                        index.transition(slot,now_changed=True)
                q=ReadPlan(index.first_batch())
                reads[len(q.addresses)]+=1
                assert index.recover()==tuple(sorted(active))
            for slot in active:
                index.transition(slot,now_changed=False)
            assert index.recover()==()
        charge(435+4060+810)
        mass=[sum(safe(g) for g in combinations(range(30),k)) for k in (2,3)]
        replacements=sum(safe(pair+(x,)) for g in groups[:-1]
                         for pair in combinations(g,2) for x in range(30) if x not in g)
        assert mass==[298,980] and replacements==266
        assert reads[28]==65
        return batches,displaced,plan.extra_probes,sorted(reads.items()),mass,replacements
    return plan.extra_probes

for name,order in [('chronological',paths),('role',sorted(paths,key=lambda p:paths.index(p)%3)),
                   ('lexical',sorted(paths))]:
    print(name,trial(order,True))
rng=Random(446)
orders=[rng.sample(paths,30) for _ in range(256)]
for order in orders[:16]: trial(order,True)
print('seeded recovery count',sorted(Counter(trial(order,False) for order in orders).items()))
print('charged incl replay',2*units)
