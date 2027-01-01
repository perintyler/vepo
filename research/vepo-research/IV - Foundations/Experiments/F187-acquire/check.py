from itertools import product,combinations
from functools import cache
X=tuple(product(range(2),repeat=4))
def forward(x):
    a,b,c,d=x
    return 2 if a*b else 2+a+c
steps=0
def tick():
    global steps
    assert steps<100000
    steps+=1
@cache
def solve(X):
    tick()
    mx=max(map(forward,X))
    my=max(forward(x[::-1]) for x in X)
    if mx+my<=6:return 0, (mx,my)
    k,j,p=min((1+max(r[0] for r in paths),i,paths) for i in range(4) if len({x[i] for x in X})>1
           for paths in [[solve(tuple(x for x in X if x[i]==b)) for b in range(2)]])
    return k, (j,[r[1] for r in p])
print('adaptive',solve(X))
for a,b in combinations(range(4),2):
    print('static',a,b)
    for u,v in product(range(2),repeat=2):
        Y=[x for x in X if x[a]==u and x[b]==v]
        tick()
        print(u,v,max(map(forward,Y)),max(forward(x[::-1]) for x in Y))
print('units',steps)
