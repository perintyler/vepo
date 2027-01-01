from itertools import combinations
from math import comb

def construct(n,edges,k):
    a,b=comb(k,2),n-k
    t=max(a,b)
    i,j=0,1
    left=range(2,2+len(edges)+t-a)
    right=range(left.stop,left.stop+n+t-b)
    links=[(x,i) for x in left]+[(j,y) for y in right]
    for x,e in zip(left,edges):
        links.extend((x,right[y]) for y in e)
    match=set()
    for clique in combinations(range(n),k):
        if all(e in edges for e in combinations(clique,2)):
            match.add((1<<i)+sum(1<<right[y] for y in clique)
                    +sum(1<<x for x in left if x-2>=len(edges) or set(edges[x-2])<=set(clique)))
    return right.stop,links,t+1,match

def distance(n,links):
    cells=[0 if all(not (x>>i&1) or x>>j&1 for i,j in links) else n+1 for x in range(1<<n)]
    for i in range(n):
        d=1<<i
        for start in range(0,len(cells),2*d):
            for x in range(start,start+d):
                a,b=cells[x],cells[x+d]
                cells[x],cells[x+d]=min(a,b+1),min(b,a+1)
    return cells

def cases():
    for n in (3,4,5):
        possible=list(combinations(range(n),2))
        for graph in range(1<<len(possible)) if n<=4 else [0,63,151,299]:
            for k in range(2,n):
                edges=[p for i,p in enumerate(possible) if graph>>i&1]
                yield construct(n,edges,k)

if __name__=='__main__':
    queries=signs=updates=hits=0
    for n,links,cut,matches in cases():
        if signs+(1<<n)>2000000 or updates+(n<<n)>10000000:
            print('cap before case',queries+1)
            break
        a=distance(n,links)
        b=distance(n,links+[(0,1)])
        delta=[v-u for u,v in zip(a,b)]
        assert min(delta)>=0 and max(delta)<=cut
        assert {x for x,d in enumerate(delta) if d>=cut}==matches
        queries+=1
        signs+=1<<n
        updates+=n<<n
        hits+=len(matches)
    print('cases',queries,'signs',signs,'paired updates',updates,'hits',hits)
