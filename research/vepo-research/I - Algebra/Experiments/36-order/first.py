from start import load
from check import lru
from solve import visible
from collections import Counter

def layout(order):
    bounds={}
    for j,plan in enumerate(order):
        for x in plan:
            bounds[x]=bounds.get(x,(j,j))[0],j
    delta=[0]*(len(order)+1)
    for a,b in bounds.values():
        delta[a]+=1
        delta[b+1]-=1
    peak=used=area=0
    for d in delta:
        used+=d
        peak=max(peak,used)
        area+=used
    return peak,area


def greedy(sets,first):
    order=[]
    remain=set(range(len(sets)))
    used=set()
    pending=Counter(v for s in sets for v in s)
    live=set()
    while remain:
        def rank(i):
            s=sets[i]
            future=len(s-live)-sum(pending[x]==1 for x in s)
            return (max(len(live|s),first),future,-len(s&live),i)
        i=min(remain,key=rank)
        order.append(i)
        remain.remove(i)
        used.update(sets[i])
        pending.subtract(sets[i])
        live={x for x in used if pending[x]}
    return order


def test():
    g,p,_=load()
    sets=[s for s,_ in p.values()]
    steps=[tuple(visible(g,t,s)[0]) for t,(s,_) in p.items()]
    n=len(sets)
    lower=max(map(len,sets))
    rank={v:j for j,v in enumerate(g)}
    orders={'original':list(range(n)),
            'size':sorted(range(n),key=lambda j:-len(sets[j])),
            'last':sorted(range(n),key=lambda j:max(rank[v] for v in sets[j])),
            'first':sorted(range(n),key=lambda j:min(rank[v] for v in sets[j])),
            'greedy':greedy(sets,lower)}
    print('lower',lower)
    for name,o in orders.items():
        print(name,*layout([sets[i] for i in o]),'lru',lru([steps[i] for i in o],lower))
    print('greedy',orders['greedy'])


if __name__=='__main__':
    test()
