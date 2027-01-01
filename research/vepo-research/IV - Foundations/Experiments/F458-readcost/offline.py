from itertools import product,combinations
from functools import cache
from random import Random
units=0
def charge(n=1):
    global units
    assert units+n<=750000
    units+=n

def make(ds,ks,blocks):
    assert sorted(sum(blocks,()))==list(range(sum(ds)))
    group=[i for i,d in enumerate(ds) for _ in range(d)]
    n=len(ds)
    graph=[(i,n+next(j for j,b in enumerate(blocks) if x in b))
           for x,i in enumerate(group)]+[(n+j,-1) for j in range(len(blocks))]
    choices=[[sum(1<<x for x in subset) for subset in combinations(
        [a for a,g in enumerate(group) if g==i],k)] for i,k in enumerate(ks)]
    states=[]
    for parts in product(*choices):
        charge()
        x=sum(parts)
        for j,b in enumerate(blocks):
            x|=(sum(x>>z&1 for z in b)%2)<<(len(group)+j)
        states.append(x)
    return graph,states

def greedy(graph,order):
    comp={a:a for edge in graph for a in edge}
    read=0
    for i in order:
        a,b=map(comp.get,graph[i])
        if a==b:
            read|=1<<i
        else:
            comp={j:(b if x==a else x) for j,x in comp.items()}
    return read

def test(ds,ks,blocks):
    graph,states=make(ds,ks,blocks)
    m=len(graph)
    rng=Random(458)
    costs=[rng.choices(range(1,20),k=m) for _ in range(3)]
    def cost(y,w):return sum(v for i,v in enumerate(w) if y>>i&1)
    answer=[]
    for mask in range(1<<m):
        charge()
        determines=len({x&mask for x in states})==len(states)
        forest=not greedy(graph,[i for i in range(m) if not (mask>>i&1)])
        assert determines==forest
        if determines:answer.append(mask)
    assert min(map(int.bit_count,answer))==sum(ds)-len(ds)
    for w in costs:
        y=greedy(graph,sorted(range(m),key=w.__getitem__,reverse=True))
        assert cost(y,w)==min(cost(mask,w) for mask in answer)
    print(ds,ks,len(states),1<<m,len(answer))

def adaptive(allow):
    graph,states=make((3,)*3,(1,)*3,((0,3),(4,6),(7,1),(2,),(5,),(8,)))
    qs=[sum(((x>>i)&1)<<j for j,x in enumerate(states)) for i in range(12)]
    if allow=='all pairs':
        qs=qs[:9]+[qs[i]^qs[j] for i,j in combinations(range(9),2) if i//3!=j//3]
    elif allow=='all linear':
        qs=[sum(((x&a).bit_count()%2)<<j for j,x in enumerate(states)) for a in range(1,512)]
    @cache
    def solve(s,d):
        charge()
        if s.bit_count()<=1:return True
        if s.bit_count()>1<<d:return False
        for q in qs:
            charge()
            a=s&q
            b=s^a
            if a and b and max(a.bit_count(),b.bit_count())<=1<<(d-1):
                if solve(a,d-1) and solve(b,d-1):return True
        return False
    print(allow,solve((1<<27)-1,5),solve.cache_info())

test((3,3,3),(1,2,1),((0,3),(4,6),(7,1),(2,),(5,),(8,)))
test((4,4),(1,2),((0,4),(1,5),(2,6),(3,7)))
test((4,4),(2,2),((0,4),(1,5),(2,6),(3,7)))
test((3,3,3),(1,1,1),((0,3,6),(1,4,7),(2,5,8)))
test((4,2,3),(3,1,1),((0,1,4,6),(2,5,7),(3,8)))
for allow in ('fixed pairs','all pairs','all linear'): adaptive(allow)
print('charged incl replay',2*units)
