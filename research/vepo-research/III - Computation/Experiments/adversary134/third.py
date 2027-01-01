from functools import cache
from collections import Counter
from itertools import product
import sys
print(sys.version)
ct=Counter()
def pair(s):
    if len(s)<2:return sum(s[0]) if s else -1
    a,b=s
    return sum(a+b)+1-max(min(a[0],b[0]),min(a[1],b[1]))
def canon(s,x,y,mode):
    if mode==1:return (s[0],*sorted(s[1:])),0,0,mode
    a=tuple(sorted(s)),x,y,mode
    b=tuple(sorted((v,u) for u,v in s)),y,x,mode
    return min(a,b)
def test(m,g,t):
    @cache
    def val(s,x,y,mode):
        ct['states']+=1
        assert ct['states']<=500000
        if any(min(z)<0 for z in s):return pair([z for z in s if min(z)>=0])
        if mode==0 and max(x,y)>=t:
            for z,num in [(s,y),(tuple((v,u) for u,v in s),x)]:
                if num==t and m-max(v for u,v in z)<g:
                    return val(*canon(tuple(sorted(z,key=lambda pair:-pair[1])),0,0,1))
            if min(x,y)>=t:return val(*canon(s,0,0,2))
            x,y=min(t+1,x),min(t+1,y)
        peak=-1
        for mask in range(8):
            ct['split']+=1
            assert ct['split']<=4000000
            X=(mode==1 and mask&1) or mask.bit_count()>=2
            X=bool(X)
            new=tuple((a-int(X and (mask>>i)&1),b-int(not X and not (mask>>i)&1)) for i,(a,b) in enumerate(s))
            peak=max(peak,1+val(*canon(new,(x+X) if not mode else 0,(y+(not X)) if not mode else 0,mode)))
        return peak
    return val(((m,m),)*3,0,0,0)
for m in range(1,9):
    g=(m+2)//3
    t=m+1-g
    T=test(m,g,t)
    print(m,g,t,T,4*m+2-g,ct,flush=True)
    assert T<=4*m+2-g

