from itertools import product
from functools import cache
units=0
def charge():
    global units
    assert units+1<=750000
    units+=1
@cache
def shapes(n):
    if n==1:return [()]
    out=[]
    for i in range(0,(n-1)//2+1):
        j=n-1-i
        for a in shapes(i) if i else [None]:
            for b in shapes(j):
                if i==j and a>b:continue
                charge()
                out.append((a,b) if a is not None else (b,))
    return out

@cache
def pairs(t):
    raw=set()
    for children in product(*(pairs(c) for c in t)):
        for bits in product(range(2),repeat=len(t)):
            charge()
            x=[pair[::1-2*b] for pair,b in zip(children,bits)]
            x+=[(1,1)]*(2-len(t))
            (a,b),(c,d)=x
            raw.add((b*d,a*d+b*c))
    # A larger sorted pair dominates because the parent edge orientation is free.
    high=0
    out=[]
    for a,b in sorted({tuple(sorted(t)) for t in raw},reverse=True):
        if b>high:
            out.append((a,b))
            high=b
    return out

def worst(t):
    # Attach a final leaf with weights 1,2.
    return max(a+2*b for a,b in pairs(t))

for n in range(2,17):
    scores=[(worst(t),t) for t in shapes(n-1)]
    a,t=min(scores)
    print(n,len(scores),a,round((n-1+a.bit_length()-1)/n,3),a**3>=1<<(2*n+3),
          sum(w**3<1<<(2*n+3) for w,_ in scores),str(t).replace('()','x').replace(',)',')'))
for typ in range(3):
    t=()
    for n in range(2,34):
        add=((),(),((),()))[typ]
        t=(t,) if typ==0 else (t,add)
        v=2+(n-1)*(1,2,4)[typ]
        if n in (4,8,16,32):
            a=worst(t)
            print('spine',typ,v,a,a**3>=1<<(2*v+3))
print('charged incl replay',2*units)
