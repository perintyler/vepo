from rewrite257 import *
from random import Random
rng=Random(257)
w=Work()
def test(S,A,B,X,Y,b):
    good=[x for x in product(*map(indices,S))if not violation(x,B)]
    todo=[(0,X)]
    known={}
    while todo:
        cost,x=heappop(todo)
        if x in known:continue
        known[x]=cost
        for y in good:
            c=hamming(x,y)
            if c<=b and y not in known:heappush(todo,(cost+c,y))
    d,moves=opt(X,Y,S,A,b,4,w)
    bound=known.get(Y,10000)-hamming(X,Y)
    assert (bound if bound<=4 else None)==d
    if d!=None:replay(X,Y,B,b,moves,lambda x:True)
    return d,moves
B=[((0,1),(1,2)),((0,2),(1,1)),((0,4),(2,1))]
S,A=make([range(3),range(3),range(3)],B)
print('persistent',test((7,3,3),A,B,(0,0,0),(1,1,0),1))
answers=Counter()
for it in range(200):
    n,k=rng.randint(2,4),rng.randint(2,3)
    B=[((i,1<<a),(j,1<<b))for i,j in combinations(range(n),2)for a,b in product(range(k),repeat=2)if not rng.randrange(4)]
    S,A=make([range(k)]*n,B)
    good=[x for x in product(range(k),repeat=n)if not violation(x,B)]
    if len(good)<2:continue
    x,y=rng.sample(good,2)
    answers[test(S,A,B,x,y,rng.randint(1,2))[0]]+=1
print(answers,w)
