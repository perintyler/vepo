from functools import cache
from itertools import product
from collections import Counter
units=0
def charge(n):
    global units
    units+=n
    assert units<420000
def acyclic(graph,omit=()):
    todo=set(graph)-set(omit)
    while todo:
        charge(len(todo))
        ready={v for v in todo if not todo.intersection(graph[v])}
        if not ready:return False
        todo-=ready
    return True
def allorders(g):
    n=len(g)
    whole=(1<<n)-1
    def children(mask,ones):
        charge(n)
        for i,p in enumerate(g):
            if mask>>i&1:continue
            if (not p or all(mask>>j&1 for j in p)
                    or any(mask>>j&1 and (ones>>j&1)!=a for j,a in p.items())):
                yield 1<<i
    @cache
    def possible(mask,ones):
        if mask==whole:return True
        return any(possible(mask|b,ones) and possible(mask|b,ones|b)
                   for b in children(mask,ones))
    can=possible(0,0)
    found=False
    for state in product([-1,0,1],repeat=n):
        m=sum(1<<j for j,v in enumerate(state) if v!=-1)
        x=sum(1<<j for j,v in enumerate(state) if v==1)
        if m!=whole and not list(children(m,x)):
            found=True
            break
    assert can!=found
    return can
def concrete(g):
    n=len(g)
    for x in product([0,1],repeat=n):
        charge(n)
        active={i:p for i,p in enumerate(g) if all(x[j]==b for j,b in p.items())}
        if not acyclic(active):return False
    return True
choices=[]
for i in range(3):
    choices.append([{j:b for j,b in zip([j for j in range(3) if j!=i],v) if b!=-1}
                    for v in product([-1,0,1],repeat=2)])
stats=Counter()
for g in product(*choices):
    online=allorders(g)
    offline=concrete(g)
    one=any(acyclic(dict(enumerate(g)),[i]) for i in range(3))
    assert not online or offline
    assert not one or online==offline
    stats[one,online,offline]+=1
print(stats)
print('units',units)
