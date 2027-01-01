from branch_map import branch_map
from frame import frame_binary
from itertools import permutations,product,combinations_with_replacement
from collections import Counter
from random import Random

C=Counter()
def table(plan):
    return {p:''.join(''.join(g[i]) for g,i in zip(plan,t)) for t in product(*(range(len(g)) for g in plan))
            for p in [tuple(i for g,i in zip(plan,t) if len(g)==2)]}

def transfer(x,m):
    y=[0]*len(x)
    for a,(j,f) in zip(x,m):
        y[j]=a^f
    return tuple(y)

def forced(T):
    return {(i,b):Counter(w for x,w in T.items() if x[i]==b) for i in range(len(next(iter(T)))) for b in (0,1)}

def compare(plan,other,exhaust):
    P,Q=map(branch_map,(plan,other))
    X,Y=map(table,(plan,other))
    A,B=forced(X),forced(Y)
    k=len(P.roles)
    eq=Counter(X.values())==Counter(Y.values())
    m=P.transport(Q)
    assert (m is not None)==eq
    if eq:
        assert P.accepts(Q,m) and all(Y[transfer(x,m)]==w for x,w in X.items())
    if exhaust:
        moves=(tuple(zip(p,b)) for p in permutations(range(k)) for b in product((0,1),repeat=k))
    else:
        moves=[tuple(zip(rng.sample(range(k),k),rng.choices((0,1),k=k))) for _ in range(3)]
    for m in moves:
        truth=all(Y[transfer(x,m)]==w for x,w in X.items())
        local=eq and all(A[i,0]==B[j,f] for i,(j,f) in enumerate(m))
        assert P.accepts(Q,m)==truth==local,(plan,other,P,Q,m)
        C['maps']+=1
        C['positive']+=truth
        assert C['maps']<=1000000
    C['cases']+=1

words=[''.join(w) for d in range(4) for w in product('ab',repeat=d)]
menus=[[] for _ in range(4)]
for g in [(w,) for w in words]+list(combinations_with_replacement(words,2)):
    menus[max(map(len,g))].append(g)
def each(plan,budget,bits):
    for count in range(4-bits):
        p=[('','')]*count+plan
        q=[tuple(sorted(g,reverse=True)) for g in frame_binary(p,2)]
        compare(p,q,True)
    for d in range(1,budget+1):
        for g in menus[d]:
            each(plan+[g],budget-d,bits+len(g)-1)

each([],3,0)
print('bounded',C,flush=True)
rng=Random(700)
for _ in range(2000):
    plan=[tuple(rng.choices(words,k=2)) for _ in range(rng.randint(1,7))]
    if rng.randrange(2):
        other=[tuple(sorted(g))[::rng.choice([-1,1])] for g in frame_binary(plan,rng.randint(1,6))]
    else:
        other=rng.sample(plan,len(plan))
    compare(plan,other,False)
print('all',C)
