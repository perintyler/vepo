from itertools import permutations,combinations,combinations_with_replacement
from math import comb
from functools import cache
ops=0
def step():
    global ops
    if ops>=395000:raise OverflowError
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
    for a in combinations_with_replacement(sorted(rows),n):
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
        summary[bad,t,v]=summary.get((bad,t,v),0)+1
    print(n,d,summary,ops,flush=True)
for n in range(2,7):
    for d in range(1,min(n,3)+1):
        try:test(n,d)
        except OverflowError:
            print('guard',n,d,ops)
            raise SystemExit
