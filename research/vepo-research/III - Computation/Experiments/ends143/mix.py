from functools import cache
from collections import Counter
from math import log2,ceil
import sys
print(sys.version)
ct=Counter()
def tick():
    assert ct['actions']<2999990
    ct['actions']+=1
def exact(limit,brute):
    @cache
    def f(u,h,k):
        assert ct['states']<490000
        ct['states']+=1
        if not u:return h,((0,h),)
        if k==1:
            return ((3*u*u+5*u+4*h*(u+2))*(1<<u))//8,((u,h),)
        options=[]
        losses=0
        for q in range(0,u+1):
            if q:losses+=f(u-q,h+q-1,k)[0]
            for t in (range(h+1) if brute else sorted({0,h})):
                if not (t+q):continue
                tick()
                val=((q+t)<<u)+losses+f(u-q,h-t,k-1)[0]
                options.append((val,(q,t)))
        s=min(v for v,a in options)
        opt=tuple(a for v,a in options if v==s and a[0]>0)
        assert opt,(u,h,k,options)
        return s,opt
    return f

value=exact(8,False)
def pick(u,h,k,rule):
    v,opt=value(u,h,k)
    return v,min(opt,key=lambda a:((-1 if rule&1 else 1)*a[0],(-1 if rule&2 else 1)*a[1]))
def encode(F,H,q,t):
    if not F:
        if len(H)<3:return H
        return H[-1:]+H[:-1]
    if q==1:B=F[:1]
    elif q==2:B=F[-1:]+F[:1]
    else:B=F[-2:][::-1]+F[:q-2]
    return B+(H[-1:]+H[:-1] if t else ())
def priority(L):
    if len(L)==1 or L[0]<L[1]:return L[0],1,0
    if len(L)==2 or L[2]>L[0]:return L[1],0,-L[0]
    if L[1]+1==L[0]:return L[2],0,-L[0]
    return float('inf'),0,0

from collections import defaultdict
import random
def trace(p,k,bits,mode):
    F,H=tuple(range(p)),()
    while F or H:
        q,t=pick(len(F),len(H),k,1)[1]
        L=encode(F,H,q,t) if mode else F[:q]+H[:t]
        yield L,bool(q)
        for i,v in enumerate(L):
            if bits>>v&1:
                assert i<q
                H=tuple(sorted(H+L[:i]))
                F=tuple(x for x in F if x not in L[:i+1])
                break
        else:
            F=tuple(x for x in F if x not in L[:q])
            H=H[t:]
            k-=1
def aggregate(batch):
    D=set()
    stages=set()
    wave=set()
    for hist in batch:
        for j,(L,a) in enumerate(hist):
            D.add(L)
            stages.add((L,a))
            wave.add((L,j))
    return len(D),len(stages),len(wave)
for p in (8,10,12):
    masks=list(range(1<<p))
    random.Random(143).shuffle(masks)
    for k in range(2,8):
        both=[]
        for m in (False,True):
            paths=[]
            total=0
            for bits in masks:
                h=list(trace(p,k,bits,m))
                assert len(h)<=bits.bit_count()+k
                if m:assert all(priority(a)<priority(b) for (a,_),(b,_) in zip(h,h[1:]))
                total+=sum(len(L) for L,_ in h)
                assert ct['hist']+len(h)<1950000
                ct['hist']+=len(h)
                paths.append(h)
            assert total==value(p,0,k)[0]
            counts=[]
            for n in (8,64,1<<p):
                assert ct['items']+len(paths)<750000
                ct['items']+=len(paths)
                counts.append(tuple(map(sum,zip(*(aggregate(paths[i:i+n]) for i in range(0,len(paths),n))))))
            both.append(counts)
        print('p k mean',p,k,total/2**p,'prefix',both[0],'ends',both[1])
print(ct)
