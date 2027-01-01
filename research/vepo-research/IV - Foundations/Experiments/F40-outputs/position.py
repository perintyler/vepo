from collections import Counter
from itertools import combinations
cost=44991
def tick():
    global cost
    if cost==155000:raise RuntimeError
    cost+=1

def run(R,ok):
    margin="?"*(R+3)
    p=margin
    for bad in range(2,R+1):
        if bad not in ok:
            p+="0"+"?"*(bad-1)+"1"+margin
    p+="0"+margin
    P=len(p)
    D=P-p.count("?")
    count=0
    for t in range(2*R+1):
        patterns=["0"*a+p+"0"*(t-a) for a in range(R+1) if 0<=t-a<=R]
        state={(1<<len(patterns))-1:1}
        for column in zip(*patterns):
            nxt=Counter()
            for bit in "01":
                keep=sum(1<<i for i,v in enumerate(column) if v in ("?",bit))
                for mask,n in state.items():
                    tick()
                    if keep&mask:nxt[keep&mask]+=n
            state=nxt
        count+=sum(state.values())
    predicted=0
    for extra in range(len(ok)+1):
        for tail in combinations(sorted(ok),extra):
            tick()
            if all(b-a in ok for a,b in combinations(tail,2)):
                span=max((0,)+tail)
                predicted+=(-1)**extra*(R-span+1)**2*2**(P-span-D*(1+extra))
    assert count==predicted
    print(R,sorted(ok),P,D,count.bit_length(),cost)
for g,s in [(3,{1}),(3,{1,3}),(5,{1,3}),(6,{1,3,6}),(7,{1,3,6})]:
    run(g,s)
