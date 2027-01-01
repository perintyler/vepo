from collections import Counter
from itertools import product
from functools import cache
from random import Random
from ribbon import render,encode,decode
from budget import fit_blob
C=Counter()
def control(p):
    names=sorted(set(g[0] for g in p if len(g)==3))
    sets=[set(x for x,f in zip(names,bits) if f) for bits in product((0,1),repeat=len(names))]
    rows=tuple(render(encode(p),s) for s in sets)
    @cache
    def cost(ws,last,limit):
        if not any(ws):return 0
        best=10**6
        for mode in [-1]+names:
            more=int(mode!=-1 and mode!=last)
            if more>limit:continue
            for arm in range(1+(mode!=-1)):
                group=[j for j,s in enumerate(sets) if mode==-1 or (mode in s)==arm]
                t=ws[group[0]][:1]
                if not t or any(q in group and w[:1]!=t for q,w in enumerate(ws)):continue
                nxt=tuple(w[1:] if j in group else w for j,w in enumerate(ws))
                best=min(best,1+more*16+cost(nxt,mode,limit-more))
        return best
    for b in range(5):
        q=fit_blob(p,b)
        val=cost(rows,-1,b)
        assert (q is None)==(val==10**6)
        if q:
            assert len(q.blob)==val+8
            assert all(render(q.blob,s)==r for s,r in zip(sets,rows))
        C['caps']+=1
    C.update(small=1,states=cost.cache_info().currsize)
    cost.cache_clear()
for row in product([b'',b'a',b'b'],repeat=6):
    control([(i,row[2*i],row[2*i+1]) for i in range(3)])
rng=Random(811)
for _ in range(350):
    control([(i,*[bytes(rng.choices(b'ab',k=rng.randint(0,3))) for _ in range(2)]) for i in range(3)])
print(C,flush=True)
def dense(x,y):
    @cache
    def cost(i,j,prev,r):
        if i==len(x) and j==len(y):return 0
        C['cells']+=1
        v=10**6
        if i<len(x) and j<len(y) and x[i]==y[j]:v=1+cost(i+1,j+1,False,r)
        n=int(not prev)
        if r>=n:
            if i<len(x):v=min(v,1+n*16+cost(i+1,j,True,r-n))
            if j<len(y):v=min(v,1+n*16+cost(i,j+1,True,r-n))
        return v
    a=[cost(0,0,False,t) for t in range(5)]
    cost.cache_clear()
    return a
rng=Random(812)
for _ in range(175):
    p=[]
    scores=[0]*5
    for i in range(2):
        def rand(n):return bytes(rng.choices(b'abc',k=n))
        a,b=b'x',b'y'
        for _ in range(rng.randint(1,3)):
            same=rand(rng.randint(14,27))
            a+=same+rand(2)
            b+=same+rand(2)
        x,y=a+b'x',b+b'y'
        p.append((i,x,y))
        r=dense(x,y)
        scores=[min(scores[j]+r[t-j] for j in range(t+1)) for t in range(5)]
    q=fit_blob(p,4,work=C)
    assert q.frontier==tuple((t,8+scores[t]) for t in range(2,5) if scores[t]<scores[t-1]),(p,q.frontier,scores)
    assert all(render(q.blob,s)==render(encode(p),s) for s in [(),(0,),(1,),(0,1)])
    C['pairs']+=2
print(C)
A,B,D,E=b'a'*19,b'b'*18,b'c'*18,b'd'*18
g=[(0,b'x'+b'x'.join([A,B,D,E])+b'x',b'y'+b'y'.join([B,D,E,A])+b'y')]
r=fit_blob(g,4)
print(r.frontier)
assert [len(encode(g))-n for _,n in r.frontier]==[0,3,4,6]
