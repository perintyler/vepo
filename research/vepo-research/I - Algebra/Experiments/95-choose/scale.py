from choose import Choices,cheapest
from collections import Counter
from math import comb
for n in (32,96):
    g=Choices()
    if n==32:
        root=g.weight(range(n),16,16)
        possible=comb(n,16)
    else:
        current=[]
        for i in range(0,n,4):
            v=range(i,i+4)
            current.append(g.either(g.leaf(v),g.leaf(v,v)))
        while len(current)>1:
            current=[g.both(current[i],current[i+1]) if i+1<len(current) else current[i] for i in range(0,len(current),2)]
        root=current[0]
        possible=1<<(n//4)
    p=[(i,1,1) for i in range(n)]
    q=p[::-1]
    w=Counter()
    t=cheapest(p,q,g,root,{i:i%7-3 for i in range(n)},work=w)
    assert all(len(s)==16 if n==32 else all((i in s)==(i//4*4 in s) for i in range(n)) for c,s in t)
    print(n,possible,len(t),w)
