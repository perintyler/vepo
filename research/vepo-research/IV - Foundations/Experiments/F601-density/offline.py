from collections import deque
from fractions import Fraction as F
caps=sum((3**w-1)//2*(w+1) for w in range(3,10))
remaining=750000-caps
assert remaining>0
def debit(n):
    global remaining
    assert 0<=n<=remaining,(n,remaining)
    remaining-=n
def edges(s,w):
    # (age, begins a component)
    nexts=tuple((a+1,c) for a,c in s)
    if s[0][0]<w:
        yield nexts+((1,True),),0
    for i,(a,new) in enumerate(s):
        if i and s[0][0]>=w:break
        if i==len(s)-1 and new:continue
        suffix=tuple((v,new and j==0) for j,(v,c) in enumerate(nexts[i+1:]))
        yield nexts[:i]+suffix,int(a==2)
def automaton(w):
    init=((1,True),)
    nodes=[init]
    index={init:0}
    E=[]
    for s in nodes:
        lst=[]
        for t,r in edges(s,w):
            if t not in index:
                index[t]=len(nodes)
                nodes.append(t)
            lst.append((index[t],r))
        E.append(lst)
    assert len(nodes)<3**w//2+1
    return nodes,E
for w in range(3,10):
    nodes,E=automaton(w)
    size=sum(map(len,E))
    print(w,len(nodes),size,remaining)

