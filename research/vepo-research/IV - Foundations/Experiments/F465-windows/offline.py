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



windows=[set(range(i,j+1)) for i in range(10) for j in range(i,11)]
groups=list(combinations(range(10),3))
def mixed(t):return sum(1<<k for k,w in enumerate(windows) if 0<len(w.intersection(t))<3)
mask={t:mixed(t) for t in groups}
cost={t:m.bit_count() for t,m in mask.items()}
for (a,b,c),value in cost.items():
    x,y,z=b-a,c-b,12+a-c
    assert value==x*y+y*z+z*x>=21

def pack(supports):
    scores={}
    for ix in combinations(range(10),3):
        charge(1)
        a,b,c=(mask[supports[i]] for i in ix)
        scores[ix]=(a&b&c).bit_count()
    def partition(left):
        if not left:
            yield (0,())
            return
        a,*rest=left
        for b,c in combinations(rest,2):
            charge(1)
            for w,p in partition([x for x in rest if x!=b and x!=c]):
                yield (w+scores[a,b,c],((a,b,c),)+p)
    return max((w,p,i) for i in range(10) for w,p in partition([j for j in range(10) if i!=j]))

def walk(rem,ts,total,cap):
    if not any(rem):
        yield ts,total
        return
    a=next(i for i,n in enumerate(rem) if n)
    for t in groups:
        if t[0]!=a or ts and ts[-1]>t:continue
        charge(1)
        if any(not rem[x] for x in t) or total+cost[t]+(9-len(ts))*21>cap:continue
        yield from walk([n-(x in t) for x,n in enumerate(rem)],ts+(t,),total+cost[t],cap)

def replay(ts,p,i):
    schedule=[]
    for block in p:
        for parts in product(*(permutations(ts[j]) for j in block)):
            charge(1)
            a,b,c=parts
            if a[0]!=b[0] and b[1]!=c[0] and a[1]!=c[1]:
                schedule.extend(a+b+c)
                break
        else:raise AssertionError()
    schedule.extend(ts[i])
    assert Counter(schedule)=={x:3 for x in range(10)}
    pairs=TriadPlan((1,)*10).pairs
    assert all(schedule[a]!=schedule[b] for a,b in pairs)
    ps={j:list(t) for j,(_,t) in enumerate(history[:-1])}
    names=[ps[j].pop(0) for j in schedule]
    assert sorted(names)==sorted(paths)
    reads=Counter()
    for start in range(11):
        active=set()
        for _,event in history[start:]:
            charge(100)
            active.update(event)
            state=tuple(int(x in active) for x in names)
            plan=TriadPlan(tuple(sum(state[x:x+3]) for x in range(0,30,3)))
            first=tuple(state[a]^state[b] for a,b in plan.pairs)
            second=tuple(state[a] for a in plan.sites(first))
            assert plan.decode(first,second)==state
            reads[len(first),len(second)]+=1
    print('schedule',schedule,'batch histogram',sorted(reads.items()))
    return sum((a+b)*n for (a,b),n in reads.items())

base=((0,1,2),)*3+((3,4,5),)*3+tuple(combinations(range(6,10),3))
initial=2*sum(cost[t] for t in base)-pack(base)[0]
cap=(3*initial-21)//5
print('incumbent cap',initial,cap)
best=initial+1
seen=Counter()
for ts,total in walk([3]*10,(),0,cap):
    charge(65)
    frequencies=Counter(sum(0<len(w.intersection(t))<3 for t in ts) for w in windows)
    universal=sum((5*m+2)//3*n for m,n in frequencies.items())
    saving,p,i=pack(ts)
    value=total*2-saving
    seen[total,universal,value]+=1
    if value<best:
        best=value
        print('solution',ts,p,i,frequencies,universal,value)
        assert replay(ts,p,i)==value+4
print('summary',seen,'charged incl replay',2*units)
