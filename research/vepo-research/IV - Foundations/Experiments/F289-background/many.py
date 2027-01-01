from itertools import combinations,product
from collections import defaultdict
from math import comb
cost=0
def analyze(m,n,w,many):
    global cost
    by=defaultdict(list)
    assert cost+m**n<=1440000
    cost+=m**n
    for z in product(range(m),repeat=n):
        if any(len(set(z[t:t+w]))!=m for t in range(n+1-w)):continue
        shape=tuple(z.count(i) for i in range(m))
        if shape==tuple(sorted(shape,reverse=True)):by[shape].append(z)
    size=sum(comb(len(group),3) for group in by.values())
    if cost+size>1440000:
        print('skip',m,n,w,cost,size)
        return
    cost+=size
    for shape,words in by.items():
        labels=[(i,k) for i in range(m) for k in range(1,shape[i]+1)]
        edges=[(x,y) for x in labels for y in labels if x[0]!=y[0]]
        masks=defaultdict(int)
        E=[];K=[]
        for j,z in enumerate(words):
            vis=[(i,z[:t+1].count(i)) for t,i in enumerate(z)]
            order={v:i for i,v in enumerate(vis)}
            E.append(sum(1<<k for k,(x,y) in enumerate(edges) if 1<=order[y]-order[x]<=w))
            K.append(frozenset(tuple(z[:t].count(i) for i in range(m)) for t in range(1,n)))
            for p in K[-1]:masks[p]|=1<<j
        for a,b,c in combinations(range(len(words)),3):
            R=E[a]&E[b]&E[c]
            if not R:continue
            ab=K[a]&K[b]
            bc=K[b]&K[c]
            ac=K[a]&K[c]
            if not (ab-K[c] and bc-K[a] and ac-K[b]):continue
            pins=ac|ab|bc
            M=(1<<len(words))-1
            for p in pins:M&=masks[p]
            assert M
            left=R
            while M:
                k=(M&-M).bit_length()-1
                M&=M-1
                if many:
                    if R&E[k]==R:
                        left=0
                        break
                else:left&=~E[k]
                if not left:break
            if left:
                print('bad',shape,words[a],words[b],words[c],sorted(pins,key=sum),
                    [e for i,e in enumerate(edges) if left>>i&1],flush=True)
                return True
    print(m,n,w,size,cost,flush=True)
if __name__=='__main__':
    for m,n,w in [(3,6,4),(3,6,5),(3,7,4),(3,7,5),(3,8,4),(4,6,5),(4,7,5)]:
        if analyze(m,n,w,True):break
