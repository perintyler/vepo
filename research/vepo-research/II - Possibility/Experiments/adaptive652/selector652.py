from upper652 import *
from functools import cache

# a=1, b=2, c=3, w=4, z=5
F=[(-5,-1,-2,4),(-5,-1,2,-4),(-5,1,-3,4),(-5,1,3,-4)]
G=[(5,)]
D={i:(i,) for i in range(1,4)}
parts=pieces(F,G,D,[],Work())
idx,_,_=index(parts,Work())
answers={}
for a,b,c,w,z in product([False,True],repeat=5):
    t=(a,b,c,w,z)
    x=dict(enumerate(t,1))
    if not valid(x,F):continue
    S=frozenset() if z else frozenset({5} if w==(b if a else c) else {4,5})
    assert set().union(*table(read(idx,x,Work())).values())=={S}
    answers[t]=S
@cache
def depth(xs):
    if len({answers[t] for t in xs})==1:return 0
    return 1+min(max(depth(tuple(t for t in xs if t[i]==b)) for b in (0,1))
                 for i in range(5) if len({t[i] for t in xs})==2)
active={i for x in answers for y in answers if answers[x]!=answers[y] and sum(a!=b for a,b in zip(x,y))==1 for i in range(5) if x[i]!=y[i]}
assert len(active)==5 and depth(tuple(answers))==4
print('selector',len(answers),len(active),depth(tuple(answers)),depth.cache_info())
for p,V,F,G,D,chunks in data():
    K=[(path,(r,g),b) for path,j,r,g,b,_ in chunks]
    parts=pieces(F,G,D,K,Work())
    idx,H,N=index(parts,Work())
    count=sum(any(len(choices)>1 for choices in tab.values()) for _,tab,_,_ in idx)
    assert count<=1
    print('ambiguous',p,count)
