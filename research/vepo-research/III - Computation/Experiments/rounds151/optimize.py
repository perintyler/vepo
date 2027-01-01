from itertools import product
from functools import cache
@cache
def solve(a,r):
    if not a:return 0,0
    assert r>0
    best=None
    w=1
    for j,x in enumerate(a):
        if not j or x!=a[j-1]:
            if j:w*=count+1
            count=0
        count+=1
        if j+1==len(a) or r>1:
            option=(w*count+solve(a[j+1:],r-1)[0],j+1)
            if not best or option<best:best=option
    return best
def stages(layers):
    return tuple(i for i,v in enumerate(layers) for _ in range(len(v)-1))+(len(layers),)
def wave(layers,status,terminal,r):
    options=[]
    repairs=[]
    passed=True
    for i,layer in enumerate(layers):
        good=[j for j,x in enumerate(layer) if x in status and status[x]==None]
        todo=[j for j,x in enumerate(layer) if x not in status]
        if passed and good:
            prefix=[x[0] for x in options]
            for j in todo:
                repairs.append(tuple(prefix+[j]+[0]*(len(layers)-i-1)))
            options.append(good[:1])
        elif not todo:
            return repairs
        else:
            passed=False
            options.append(todo)
    if terminal in status:return repairs
    a=stages(options)
    cost,depth=solve(a,r)
    limit=a[depth-1]
    q=a[:depth].count(limit)
    menu=[x if j<limit else x[:q] if j==limit else x[:1] for j,x in enumerate(options)]
    return repairs+list(product(*menu))

