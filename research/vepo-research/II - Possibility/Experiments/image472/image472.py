from files471 import *
from math import log2
def image(n,C,required,boundary,L):
    active=reduce(or_,(a|b for a,b in C.values()),0)
    direct=reduce(or_,(a|b for a,b in C.values() if (a|b).bit_count()==1),0) if boundary else 0
    hidden=active^direct
    rows=[(s,a,b) for s,(a,b) in C.items() if s in required or (a|b)&hidden]
    groups=components(a|b for s,a,b in rows)
    free=active^reduce(or_,groups,0)
    assert not free&hidden
    out=Counter({1<<(n-active.bit_count()):1<<free.bit_count()})
    for m in groups:
        tests=[(s,a,b) for s,a,b in rows if m&(a|b)]
        target=required.intersection(s for s,a,b in tests)
        L.charge("rows",1<<m.bit_count(),2000000)
        L.charge("checks",len(tests)<<m.bit_count())
        profile=Counter()
        for x in subsets(m):
            observed=frozenset(s for s,a,b in tests if a&~x or b&x)
            if target<=observed:profile[x&direct,observed]+=1
        new=Counter()
        for i,v in Counter(profile.values()).items():
            for j,w in out.items():
                L.charge("pairs",1)
                new[i*j]+=v*w
        out=new
    return out

def metrics(n,C,required):
    D,E=Work(),Work()
    hist=image(n,C,required,False,D)
    assert hist==image(n,C,required,True,E)
    count=sum(hist.values())
    weight=sum(x*y for x,y in hist.items())
    print("image",count,"log",log2(count),"mass",weight,"bits",log2(weight)-sum(x*y*log2(x) for x,y in hist.items())/weight)
    print("hist",sorted(hist.items()),dict(D),dict(E))

def scopes(C):
    lengths=defaultdict(int)
    parts=defaultdict(int)
    for s,(a,b) in C.items():
        lengths[len(s)]|=a|b
        for i,c in enumerate(s):parts[len(s),i,c]|=a|b
    for F in (lengths,parts):
        print(len(F),sorted(Counter(m.bit_count() for m in F.values()).items()),sum(1<<m.bit_count() for m in F.values()))
        print(sorted([(v.bit_count(),k) for k,v in F.items()],reverse=True)[:8])
    print("length component",sorted(m.bit_count() for m in components(lengths.values())))
def main():
    L=Work()
    paths,rows,stable=load(sys.argv[1],L)
    f,C=discover(rows,stable,L)
    metrics(len(paths),C,set())
    metrics(len(paths),C,{s for s,(a,b) in C.items() if a and b})
    scopes(C)
    print(dict(L))
if __name__=="__main__":main()
