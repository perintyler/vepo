from signed import *
def inspect(f,L,x):
    assert f.cost(x)==L
    d={b:f.cost(x^b)-L for b in bits(x)}
    budget=sum(max(0,v) for v in d.values())
    toll={b:max(0,-v) for b,v in d.items()}
    live=sum(b for b,v in toll.items() if v<budget)
    edges=Counter()
    for m,w in f.old.items():
        a=m&x
        if a.bit_count()>=2 and sum(toll[j] for j in bits(a))<budget:edges[0,a]+=w
    for m,w in f.new.items():
        if m&~x:continue
        a=m&live
        if a.bit_count()>=2:
            a=sum(j for j in bits(a) if any(toll[k]+toll[j]<budget for k in bits(a^j)))
            if a:edges[1,a]+=w
    groups=Counter()
    for b in bits(live):
        key=(d[b],tuple(i for i,(_,a) in enumerate(edges) if a&b))
        if key!=(0,()):groups[key]|=b
    return budget,d,groups,edges
if __name__=='__main__':
    for tag in hard:
        f,L,lo,x=data(tag)
        z,d,G,F=inspect(f,L,x)
        print(tag,z,len(G),len(F),Counter((k,m.bit_count()) for k,m in F))
        if tag=='021':
            print([(v,m.bit_count(),len(sig)) for (v,sig),m in sorted(G.items())])
            for (k,m),w in F.items():print(k,w,list(labels(m)))
