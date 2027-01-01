import json
from itertools import combinations
from collections import Counter
from pathlib import Path
from random import Random
from triad_plan import TriadPlan
from itertools import permutations,product
here=Path(__file__).resolve().parent
current=json.loads((here.parent/'F457-layout/current.json').read_text())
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




edges={}
schedule=[]
for i in (0,3):
    schedule.extend(i+j for j in (0,1,2,1,0,2,1,0,2))
    for a,b in TriadPlan((1,)*3).pairs:
        a+=3*i
        b+=3*i
        edges[a//3,b//3]=a
        edges[b//3,a//3]=b
for i in range(6,10):
    for j in range(6,10):
        if i!=j:
            edges[i,j]=len(schedule)
            schedule.append(j)
assert len(set(edges.values()))==len(edges)==24
assert all(x//3==i and schedule[x]!=schedule[edges[j,i]] for (i,j),x in edges.items())
ps={j:list(t) for j,(_,t) in enumerate(history[:-1])}
names=[ps[j].pop(0) for j in schedule]
assert sorted(names)==sorted(paths)
for _,ev in history:
    assert len({names.index(path)//3 for path in ev})==len(ev)

hist=Counter()
for start in range(11):
    active=set()
    for _,event in history[start:]:
        charge(300)
        active.update(event)
        state=tuple(int(x in active) for x in names)
        counts=tuple(sum(state[i:i+3]) for i in range(0,30,3))
        def mixed(i):return counts[i] in (1,2)
        result=[c//2 for c in counts for _ in range(3)]
        batch1=[]
        batch2=[]
        subplans=[]
        for block in (range(3),range(3,6),range(6,10)):
            ms=[i for i in block if mixed(i)]
            if len(ms)>=3:
                group=ms[:3]
                ms=ms[3:]
                sites=[]
                for i in group:
                    row=[edges[i,j] for j in group if j!=i]
                    if i==group[2]:row.reverse()
                    sites+=row+[next(x for x in range(3*i,3*i+3) if x not in row)]
                plan=TriadPlan(tuple(counts[i] for i in group))
                for x,y in plan.pairs:
                    assert edges[sites[x]//3,sites[y]//3]==sites[x]
                    assert edges[sites[y]//3,sites[x]//3]==sites[y]
                batch1.extend((sites[x],sites[y]) for x,y in plan.pairs)
                subplans.append((sites,plan))
            for i in ms:subplans.append((list(range(3*i,3*i+3)),TriadPlan((counts[i],))))
        p=iter(state[x]^state[y] for x,y in batch1)
        tasks=[]
        for sites,plan in subplans:
            first=tuple(next(p) for _ in plan.pairs)
            ids=plan.sites(first)
            batch2.extend(sites[i] for i in ids)
            tasks.append((sites,plan,first,ids))
        assert not list(p)
        b=iter(state[x] for x in batch2)
        for sites,plan,first,ids in tasks:
            bits=plan.decode(first,tuple(next(b) for _ in ids))
            for x,v in zip(sites,bits):result[x]=v
        assert not list(b) and tuple(result)==state
        m=sum(map(mixed,range(10)))
        assert len(batch1)+len(batch2)==(5*m+2)//3
        hist[m,len(batch1),len(batch2)]+=1
print('schedule',schedule)
print('pairs',sorted((v,edges[j,i]) for (i,j),v in edges.items() if i<j))
print('m and batches',sorted(hist.items()))
print('total',sum((a+b)*n for (m,a,b),n in hist.items()))
print('charged incl replay',units*2)
