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

for p in (6,8,10,12,14):
    gates=set()
    cost=Counter()
    for bad in range(1<<p):
        healthy=done=failed=ok=repeat=0
        def ask(L,d):
            global healthy,done,failed,ok,repeat
            assert cost['calls']<400000
            cost.update(pos=len(L),calls=1)
            gates.add((d,L))
            for j in L:
                if bad>>j&1:
                    repeat+=failed>>j&1
                    failed|=1<<j
                    return j
                healthy|=1<<j
            ok+=1
            for j in L:done|=1<<j
            return None
        i=ask(tuple(range(p)),0)
        if i!=None:
            for v in range(i+1,p):ask((v,i),1)
            for a in (0,p//2):
                L=tuple(j for j in range(a,a+p//2) if healthy>>j&1)
                if L:ask(L,2)
        assert failed==bad and done==healthy==(1<<p)-1-bad and ok<=2
        cost.update(repeat=repeat,violations=int(ok+repeat>2))
    print('p sentinel positions stage+labels mean-repeats cap-violations calls capped-opt block',p,cost['pos']/2**p,len(gates),cost['repeat']/2**p,cost['violations'],cost['calls'],value(p,0,2)[0]/2**p,2*(3*(p//2)**2+5*p//2)/8)
print(ct)
def bounds(p,s):
    L=log2(p/s)
    S=s+2
    Q=ceil(2*log2(p))
    b=int(L-2*log2(L)-4)
    if b<2:return
    g=(S+b-2)//(b-1)
    m=g*b*(2**b-1)
    assert S<=m<=p
    assert m+log2(p+1)<=p-s-1
    U=(p//2+1)*(Q+g)+(m+1)*S+2*p
    print('p-exp',int(log2(p)),'s-exp',int(log2(s)),'b g m/p Q logtarget upper/target',b,g,m/p,Q,log2(p*s)-log2(2*L),(U/(p*s))*(2*L))
for j in (24,32,40,48,64,80,120,240,480,800):
    bounds(2**j,2**(j//2))

