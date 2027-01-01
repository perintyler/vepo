from once import compile_once,_emit,_basis
from collections import Counter
from itertools import product,permutations
from random import Random

def masks(n):
    return [tuple(j for j in range(n) if i>>j&1) for i in range(1<<n)]

def words(d):
    return [w for i in range(d+1) for w in product('ab',repeat=i)]

def menus(d):
    W=words(d)
    return [[(w,) for w in W if len(w)==k]+[(x,y) for x in W for y in W if x!=y and max(len(x),len(y))==k] for k in range(d+1)]

def catalog(n,d):
    M=menus(d)
    A=masks(n)
    table={}
    def visit(X,free,room,cost):
        k=tuple(X)
        table[k]=min(table.get(k,cost),cost)
        for r in range(1,room+1):
            for g in M[r]:
                added=3+sum(map(len,g))
                if len(g)==1:
                    visit([w+g[0] for w in X],free,room-r,cost+added)
                else:
                    for i in free:
                        visit([w+g[i in mask] for w,mask in zip(X,A)],free-{i},room-r,cost+added)
    visit([()]*len(A),set(range(n)),d,0)
    return table

C=Counter()
W=words(2)
T=catalog(2,2)
for a,b,c,d in product(W,repeat=4):
    A=(a,b,c,d)
    base=min(range(4),key=lambda i:len(A[i]))
    if len(a)+len(d)!=len(b)+len(c):
        feasible=False
    else:
        got=_basis(A[base],{i:A[base^(1<<i)] for i in range(2)},lambda i,j:A[base^3],C)
        feasible=got.plan is not None and all(_emit(got.plan,m)==A[base^i] for i,m in enumerate(masks(2)))
    assert feasible==(A in T),(A,got)
    C['tables']+=1
print('two',len(T),C,flush=True)
T=catalog(3,4)
print('catalog',len(T),flush=True)
def test(plan):
    observed=tuple(_emit(plan,m) for m in masks(3))
    got=compile_once(plan,3,work=C)
    assert (got.plan is not None)==(observed in T),(plan,observed,got)
    if got.plan is not None:
        assert observed==tuple(_emit(got.plan,m) for m in masks(3))
        names=[g[0] for g in got.plan if len(g)==3]
        assert len(set(names))==len(names)
        cost=sum(3+sum(map(len,g if len(g)==1 else g[1:])) for g in got.plan)
        assert cost==T[observed],(plan,got,cost,T[observed])
    C[got.reason]+=1
stages=[(i,x,y) for i in range(3) for w in [('a',),('b',)] for x,y in [(w,()),((),w)]]+[(('a',),),(('b',),)]
for k in range(5):
    for plan in product(stages,repeat=k):
        test(plan)
print('bounded',C,flush=True)
rng=Random(740)
for _ in range(3000):
    plan=[]
    for i in range(4):
        plan.append((rng.randrange(3),rng.choice([(),('a',),('b',)]),rng.choice([(),('a',),('b',)])))
    test(plan)
print('all',C)
