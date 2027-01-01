from paired682 import *
def test():
    rng=Random(682)
    V={1,2,3,4,5}
    grid=[dict(zip(sorted(V),b)) for b in product([False,True],repeat=len(V))]
    def literal():return rng.choice([*V,*(-i for i in V),TRUE,-TRUE])
    allcases=mult=ties=distinct=changed=feasible=0
    for _ in range(360):
        x=rng.choice(grid)
        B={q for q in [(literal(),literal()) for i in range(4)] if valid(x,[q])}
        F=B|{(literal(),literal()) for i in range(4)}
        K=[(rng.randrange(2),(literal(),literal()),rng.randrange(1,5)) for i in range(7)]
        D={j:K[j][1] for j in rng.sample(range(7),rng.randrange(4))}
        a=Pair(x,B,F,D,K)
        expected=defaultdict(set)
        old=[u for u in grid if valid(u,B) and labels(u,a.obs)==a.input]
        mult+=len(old)>1
        for y in grid:
            if not valid(y,F) or labels(y,D)!=labels(x,D):continue
            out=frozenset(labels(y,a.obs))
            bits=min(sum(o[i]!=y[i] for i in V) for o in old)
            delta=[K[i] for i in a.input^out]
            c=len({p for p,q,n in delta}),sum(n for p,q,n in delta),bits
            expected[c].add(out)
        best={c:m for c,m in expected.items() if not any(d!=c and all(i<=j for i,j in zip(d,c)) for d in expected)}
        assert a.images()==best
        u=rng.choice(old)
        assert Pair(u,B,F,D,K).images()==best
        allcases+=1
        feasible+=bool(best)
        ties+=sum(len(s)>1 for s in best.values())
        distinct+=sum(map(len,best.values()))
        changed+=bool(best and not valid(x,F))
    print('tiny',allcases,mult,feasible,changed,ties,distinct)
def triangle():
    grid=list(product([0,1],repeat=4))
    classes=defaultdict(set)
    for a,*b in grid:classes[tuple(a&i for i in b)+(a,)].add((a,*b))
    points=[(0,0,0,1),(0,0,0,0),(1,1,1,1)]
    def dist(i,j):
        return min(sum(u!=v for u,v in zip(x,y)) for x in classes[points[i]] for y in classes[points[j]])
    assert (dist(0,1),dist(1,2),dist(0,2))==(1,1,3)
    print("triangle",1,1,3)
if __name__=='__main__':test();triangle()
