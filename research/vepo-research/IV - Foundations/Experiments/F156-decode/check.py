from itertools import product,combinations
from collections import Counter
from math import comb,log2,exp
ops=0
def tick(n):
    global ops
    ops+=n
    assert ops<=420000
for w,r in [(4,2),(5,2),(6,3),(8,2)]:
    counts=Counter()
    out=Counter()
    N=comb(w,r)*2**w
    for x in product((0,1),repeat=w):
        for s in combinations(range(w),r):
            tick(w+r)
            c=max((i for i in s if not x[i]),default=-1)
            y=x[c+1:] if c>=0 else ()
            counts[c]+=1
            out[c,y]+=1
    assert counts[-1]*2**r==N
    H=sum(b*log2(N/b) for b in counts.values())/N
    P=K=0.
    for (c,y),mass in out.items():
        tick(1)
        if c<0:continue
        Z=y.count(0)
        a=(r/w)*comb(w-1-Z,r-1)/comb(w-1,r-1)
        assert abs(mass/N-a*2**(-len(y)-1))<1e-14
        P-=mass/N*log2(a)
        K+=mass/N*log2(mass*2**len(y)/counts[c])
    f=2**(-r)
    assert abs((H-P)-(1-f+f*r+K))<1e-12
    print('w r H side rate residual',w,r,H,P,H-P,K)
for j in [3,5,10,15,20]:
    r=2**j
    w=r**4
    f=2.**(-r)
    J=2-r*f/(1-f)
    D=J*(w+1)/(r+1)-1
    Z=(D-J+1)/2
    hg=log2(D+1)+D*log2(1+1/D)
    hb=f*r-(1-f)*log2(1-f)
    # Use log e / D to avoid losing precision at large D
    hg=log2(D+1)+log2(exp(1))
    P=(1-f)*(log2(w/r)+(r-1)*Z/(w-1)*log2(exp(1)))
    print('r rate upper',r,hb+(1-f)*hg-P)
# t=6 with one round startup delay and windows of width 2, spacing 4.
n,t=11,6
windows=[(3,4),(7,8)]
hits=0
for x in product((0,1),repeat=n-1):
    z={0,n}|{i+1 for i,v in enumerate(x) if not v}
    if any(b-a>t for a,b in zip(sorted(z),sorted(z)[1:])):continue
    choices=[[None]+[i for i in win if i in z] for win in windows]
    for c in product(*choices):
        tick(n+t)
        ready={0:0,n:0}
        for i,pos in enumerate(c):
            if pos is not None:ready[pos]=min(ready.get(pos,1),1)
            else:
                l=windows[i-1][0] if i else 0
                u=windows[i+1][-1] if i+1<len(windows) else n
                ready.update({a:0 for a in z if l<=a<=u})
        finish=0
        for j in range(1,n+1):
            start=min(finish,ready.get(j-1,n+1))
            finish=start+1
            assert finish<=t
        hits+=1
print('schedules',hits,'units',ops)
