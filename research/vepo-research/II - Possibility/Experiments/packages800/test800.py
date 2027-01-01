from pkg800 import *
from random import Random
w=Budget()
def add(a,b):
    w.charge('pairs',len(a)*len(b))
    return {i+j for i in a for j in b}
def alltrees(seq):
    if len(seq)==1:
        yield seq[0]
        return
    for mask in range(1,2**len(seq)-1,2):
        for left in alltrees([s for i,s in enumerate(seq) if mask>>i&1]):
            for right in alltrees([s for i,s in enumerate(seq) if not mask>>i&1]):
                yield left,right
def support(t):
    if type(t)==set:return t
    return add(support(t[0]),support(t[1]))
def score(t,need):
    if type(t)==set:return 0
    x,y=t
    a,b=support(x),support(y)
    w.charge('scan',len(a)*len(b))
    ar={i for i in a if any(i+j in need for j in b)}
    br={j for j in b if any(i+j in need for i in a)}
    f=(1+max(a))*(1+max(b))
    r=sum(min(max(a),d)-max(0,d-max(b))+1 for d in need)
    return f+r+score(x,ar)+score(y,br)

def check(seq,need):
    best,count,total,greedy,size=optimum(seq,sum(1<<i for i in need),w)
    costs=[score(t,need) for t in alltrees([set(members(j)) for j in seq])]
    assert (best,count,total)==(min(costs),costs.count(best),len(costs))
    w['trees']+=total
    return best,greedy
rng=Random(58756)
for i in range(100):
    seq=[rng.choice([1,3,3,5,7,9,11,13,15,17]) for _ in range(2+i%5)]
    sup={0}
    for k in seq:sup=add(sup,set(members(k)))
    rng.sample(sorted(sup),rng.randint(1,len(sup)))
    assert check(seq,sup)[0]==split(seq,Budget())[0]
for i in range(200):
    seq=[rng.choice([1,3,3,5,7,11,13,15,21,23,31]) for _ in range(1+i%9)]
    sup=1
    for x in seq:sup=convolve(sup,x,w)
    assert split(seq,Budget())[0]==optimum(seq,sup,w)[0]
assert split([3,17,1],Budget())[0]==optimum([3,17,1],51,w)[0]
print('tiny',dict(w))
