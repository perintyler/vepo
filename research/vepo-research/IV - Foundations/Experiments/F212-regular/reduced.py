from itertools import permutations,combinations,combinations_with_replacement
from math import comb
from functools import cache
ops=0
def step():
    global ops
    if ops>=200000:raise OverflowError
    ops+=1
def test(n,d):
    W=[sum(1<<(n*i+j) for i,j in enumerate(p)) for p in permutations(range(n))]
    T=[sum(1<<i for i,p in enumerate(W) if p>>j&1) for j in range(n*n)]
    @cache
    def game(S):
        step()
        if S.bit_count()==1:return 0
        return min(max(game(X),1+game(X^S)) for t in T if 0<(X:=t&S)<S)
    summary={}
    rows=[sum(1<<j for j in p) for p in combinations(range(n),d)]
    reps=set()
    rows.sort()
    images=[{x:sum(((x>>j)&1)<<p[j] for j in range(n)) for x in rows} for p in permutations(range(n))]
    def grow(a,s):
        step()
        if any(c>d or c+n-len(a)<d for c in s):return
        if len(a)==n:
            yield a
            return
        for x in rows:
            if x>=a[-1]:
                yield from grow(a+(x,),[c+((x>>j)&1) for j,c in enumerate(s)])
    for a in grow((rows[0],),[rows[0]>>j&1 for j in range(n)]):
        if a in reps:continue
        reps.update(tuple(sorted(f[x] for x in a)) for f in images)

        step()
        if any(sum(x>>j&1 for x in a)!=d for j in range(n)):continue
        # All row permutations removed. Column permutations only add redundant tests.
        g=sum(x<<(i*n) for i,x in enumerate(a))
        bad=sum(a.count(x)!=d for x in a)
        answers={}
        for i,w in enumerate(W):
            free=w&~g
            answers[free]=answers.get(free,0)|(1<<i)
        t=game(answers[0])
        v=max(game(S)-z.bit_count() for z,S in answers.items())
        assert t<=v and 4*d*v<=2*d*n*(d-1)-bad
        assert (2*v==n*(d-1))==(bad==0)
        assert comb(n+t,t)>=answers[0].bit_count()
        if d>=2:
            assert answers[0].bit_count()*(d**(d-2))**n>=((d-1)**(d-1))**n
        print(a,bad,t,v,ops,flush=True)
        summary[bad,t,v]=summary.get((bad,t,v),0)+1
    print(n,d,summary,ops,flush=True)
try:test(6,3)
except OverflowError:print("guard",ops)
