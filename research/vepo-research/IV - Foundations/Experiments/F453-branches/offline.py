from itertools import product,combinations
from collections import defaultdict,Counter
from math import log2
units=0
def charge(n):
    global units
    assert units+n<=750000
    units+=n

def test(n,E):
    classes=defaultdict(list)
    for x in product(range(4),repeat=len(E)):
        charge(2*len(E))
        s=[0]*n
        p=[]
        for (u,v),a in zip(E,x):
            s[u]+=a//2
            s[v]+=a%2
            p.append((a//2)^(a%2))
        classes[tuple(s),tuple(p)].append(x)
    stats=Counter()
    for states in classes.values():
        charge(len(E)*len(states))
        U=[i for i in range(len(E)) if any(x[i]!=states[0][i] for x in states)]
        labels=list(range(n))
        degree=Counter()
        extra=[]
        for i in U:
            u,v=E[i]
            degree[u]+=1
            degree[v]+=1
            if labels[u]==labels[v]:
                extra.append(i)
            else:
                a,b=labels[u],labels[v]
                labels=[a if x==b else x for x in labels]
        assert all(z>=2 for z in degree.values())
        assert len(extra)==len(U)-n+len(set(labels))
        assert len({tuple(x[i]%2 for i in extra) for x in states})==len(states)
        stats[len(states),len(extra),max(degree.values(),default=0)]+=1
    print(n,len(E),sorted(stats.items()))
for n in (3,4):
    test(n,list(combinations(range(n),2)))
test(5,[(0,1),(1,2),(2,0),(0,3),(3,4),(4,0)])
test(5,[(0,1),(1,2),(2,3),(3,4),(4,0),(0,2),(1,3)])
print('charged incl replay',2*units)
