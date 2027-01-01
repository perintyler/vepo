from reuse792 import *
from random import Random
rng=Random(317)
w=Budget()
def seq(curved):
    n=rng.randint(1,35)
    if curved:
        diffs=sorted((rng.randrange(-3,4),rng.randrange(-3,4)) for _ in range(n-1))
        vals=[(0,0)]
        for h,b in diffs:vals.append((vals[-1][0]+h,vals[-1][1]+b))
        return dict(enumerate(vals,rng.randrange(5)))
    return {j:(rng.randrange(6),rng.randrange(6)) for j in range(n) if not j or rng.randrange(3)}
for i in range(1000):
    a,b=seq(i%2),seq(i%3)
    d=sorted({k+j for k in a for j in b})
    d=d[::rng.randint(1,3)]
    combine(a,b,d,w)
    shifted={k+9:(x-7,y+3) for k,(x,y) in a.items()}
    combine(b,shifted,[i+9 for i in d],w)
    if len(d)>1:combine(a,b,d[:-1],w)
assert not convex({0:(0,0),2:(0,0)},w)
assert not convex({0:(0,0),1:(0,1),2:(0,0)},w)
combine(dict.fromkeys(range(40),(0,0)),dict.fromkeys(range(70),(0,0)),list(range(109)),w)
print('tiny',dict(w))
