from functools import lru_cache
from itertools import combinations


def reduced(n,r):
    visits=0
    @lru_cache(None)
    def depth(a,b,c):
        nonlocal visits
        if a+b+c<=1:
            return 0
        best=10000
        for x in range(min(r,a)+1):
            for y in range(min(r-x,b)+1):
                visits+=1
                assert visits<=3000000
                if 0<a-x+y<a+b+c:
                    best=min(best,1+max(depth(a-x,y,0),depth(x,b-y,c)))
        assert best<10000
        return best
    costs=[1+depth(s,n-s,1) for s in range(r+1)]
    size=depth.cache_info().currsize
    assert size<=50000
    return costs,size,visits


def brute(n,r):
    def row(x):
        return sum(1<<(2*i+v) for i,v in enumerate([x>>i&1 for i in range(n)]+[0]))
    queries=[row(x) for x in range(1<<n) if x.bit_count()<=r]
    targets=[row((1<<n)-1-(1<<i)) for i in range(n)]
    hypotheses=(1<<(2*n+2))-1
    @lru_cache(None)
    def tree(h):
        if all(h&t in (0,h) for t in targets):
            return 0
        return 1+min(max(tree(h&q),tree(h&~q)) for q in queries if h&q not in (0,h))
    first=[1+max(tree(hypotheses&q),tree(hypotheses&~q)) for q in queries]
    exact=tree(hypotheses)
    assert min(first)==exact and len(set(first))>=1
    fixed=tries=None
    if n<=5:
        tries=0
        for k in range(exact,n+2):
            for family in combinations(queries,k):
                tries+=1
                assert tries<=100000
                groups=[hypotheses]
                for q in family:
                    groups=[g for h in groups for g in (h&q,h&~q) if g]
                if len(groups)==2*n+2:
                    fixed=k
                    break
            if fixed:
                break
    return first,fixed,tries,tree.cache_info().currsize


if __name__=='__main__':
    for n in list(range(3,13))+[16,24,32]:
        for r in range(1,min(n,9)):
            costs,size,visits=reduced(n,r)
            fixed=tries=states=None
            if n<=6:
                first,fixed,tries,states=brute(n,r)
                assert first==[costs[x.bit_count()] for x in range(1<<n) if x.bit_count()<=r]
            print(n,r,min(costs),costs[0],costs.index(min(costs)),fixed,tries,states,size,visits)
