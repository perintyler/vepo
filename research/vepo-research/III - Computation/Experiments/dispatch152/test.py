from dispatch import *
from random import Random
import sys
print(sys.version)
rng=Random(152)
work=0
def test(h,a,b,t):
    global work
    assert work+h<2650000
    work+=h
    changed=None;cnt=0;ways=1;prefix=0
    for i in reversed(range(h)):
        common=diff=0
        for j in (0,1):
            x,y=a[j]>>i&1,b[j]>>i&1
            if x!=y:
                diff+=1
                k=prefix+(j<<i)
                changed=k if changed is None else min(changed,k)
            if x==y==0:
                if not common:prefix|=j<<i
                common+=1
        cnt+=diff*ways*(1<<i)
        ways*=common
        if not ways:break
    if ways and t:
        cnt+=ways
        changed=prefix if changed is None else min(changed,prefix)
    assert compare(h,a,b,t)==(cnt,changed),(h,a,b,t,compare(h,a,b,t),(cnt,changed))
for h in range(1,5):
    vals=range(1<<h)
    for x in vals:
        for y in vals:
            for u in vals:
                for v in vals:
                    for t in (0,1):test(h,(x,y),(u,v),t)
for h in (5,9,17,32,61,64,65,127,1024,4096,16384):
    for _ in range(min(250,100000//h)):
        a,b,m=rng.getrandbits(h),rng.getrandbits(h),rng.getrandbits(h)
        test(h,(a&m,~a&m),(a&b,~a&b),rng.randrange(2))
        z=rng.getrandbits(h)
        assert extract(z,m,h)==sum(((z>>i)&1)<<j for j,i in enumerate(i for i in range(h) if (m>>i)&1))
        work+=h
    print(h,'bound bits',round(h*1.58496250072+0.58496250072,2),'selector',2*h,'checked positions',work)
print(work)

