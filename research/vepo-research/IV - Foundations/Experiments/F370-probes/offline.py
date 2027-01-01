from functools import cache
from itertools import product,combinations_with_replacement as choose
from fractions import Fraction
from math import prod
from probe_curve import forecast

units=instances=budgets=loss=tight=certified=0
def charge(n):
    global units
    assert units+n<=750000
    units+=n
@cache
def optimal(S,q):
    charge(1)
    answer=prod(map(max,S))
    if q:
        for i,row in enumerate(S):
            if len(row)<2:continue
            for j,w in enumerate(row):
                charge(1)
                T=S[:i]+S[i+1:]
                R=T+(row[:j]+row[j+1:],)
                answer=max(answer,w*optimal(T,q-1)+optimal(tuple(sorted(R)),q-1))
    return answer
pools=[s for n in (1,2,3) for s in choose(range(1,4),n)]
for size in (2,3):
    for S in choose(pools,size):
        f=forecast(S)
        quota=sum(len(x)-1 for x in S)
        charge(prod(map(len,S))*(quota+1)+1)
        instances+=1
        Z=prod(map(sum,S))
        assert len(f.order)==quota
        assert len(f.success)==len(f.upper)==quota+1
        totals=[0]*(quota+1)
        for x in product(*(range(len(row)) for row in S)):
            w=prod(row[j] for row,j in zip(S,x))
            guess=list(f.last)
            pending=set(range(size))
            used=0
            remaining=[[j for k,j in f.order if k==i]+[f.last[i]] for i in range(size)]
            for i,L in enumerate(remaining):
                assert sorted(L)==list(range(len(S[i])))
                guess[i]=L[0]
            totals[0]+=w*(tuple(guess)==x)
            for i,j in f.order:
                if i not in pending:continue
                assert remaining[i].pop(0)==j
                if x[i]==j:pending.remove(i)
                else:guess[i]=remaining[i][0]
                used+=1
                totals[used]+=w*(tuple(guess)==x)
            assert tuple(guess)==x
            for k in range(used+1,quota+1):totals[k]+=w
        for q,t in enumerate(totals):
            budgets+=1
            v=Fraction(optimal(tuple(sorted(S)),q),Z)
            assert Fraction(t,Z)==f.success[q]<=v<=f.upper[q]<=1
            assert not f.log_concave or v==f.success[q]==f.upper[q]
            loss+=v>f.success[q]
            tight+=v==f.upper[q]
            certified+=f.log_concave
print('instances budgets loss tight certified',instances,budgets,loss,tight,certified)
print('units with replay',2*units)
