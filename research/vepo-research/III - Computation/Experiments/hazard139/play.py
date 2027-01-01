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
        if not u:return h,None
        if k==1:
            return ((3*u*u+5*u+4*h*(u+2))*(1<<u))//8,(u,h)
        options=[]
        losses=0
        for q in range(0,u+1):
            if q:losses+=f(u-q,h+q-1,k)[0]
            for t in (range(h+1) if brute else sorted({0,h})):
                if not (t+q):continue
                tick()
                val=((q+t)<<u)+losses+f(u-q,h-t,k-1)[0]
                options.append((val,(q,t)))
        return min(options)
    return f

def logs(p,j):
    x=p
    for _ in range(j):x=max(1.,log2(x))
    return x
def play(p,K,mask,mode):
    fresh=list(range(p))
    known=[]
    done={}
    total=calls=0
    k=K
    while fresh or known:
        tick()
        assert k
        u,h=len(fresh),len(known)
        if not u or k==1:q,t=u,h
        elif mode=='optimal':q,t=best(u,h,k)[1]
        else:
            q=min(u,ceil(logs(p,1)+logs(p,k-1)))
            t=0
        assert q+t
        seq=fresh[:q]+known[:t]
        total+=len(seq)
        calls+=1
        bad=next((i for i,x in enumerate(seq) if mask>>x&1),None)
        if bad is None:
            for x in seq:done[x]=True
            fresh=fresh[q:]
            known=known[t:]
            k-=1
        else:
            assert bad<q
            known+=fresh[:bad]
            done[fresh[bad]]=False
            fresh=fresh[bad+1:]
    assert done=={i:not(mask>>i&1) for i in range(p)}
    assert calls<=K+mask.bit_count()
    return total
best=exact(12,False)
for p in (4,8,12):
    for k in range(1,6):
        opt=best(p,0,k)[0]
        assert opt==sum(play(p,k,m,'optimal') for m in range(1<<p))
        simple=sum(play(p,k,m,'width') for m in range(1<<p))
        q,r=divmod(p,k)
        block=sum(x*(3*x+5)/8 for x in [q]*(k-r)+[q+1]*r)
        print(p,k,opt/2**p,simple/2**p,block,ct,flush=True)
        assert opt<=simple and opt<=block*(1<<p)

