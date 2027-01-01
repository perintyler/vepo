from pin418 import *

def reverse_slice(t,old,opt,rest,depth,h,L):
    rev=opt[::-1]
    r=rest[::-1]
    tables=[inverse([z-rev[i+j] for j,z in enumerate(r[:depth+1-i])]) for i in range(t.opt.bit_count()+1)]
    vector=tuple(t.mass(t.queries)+sum(tab[(old^t.opt)&m] for m,tab in terms) for terms in t.costs)
    link={x:[] for x in onebits(t.opt)}
    for i,terms in enumerate(t.costs):
        for m,tab in terms:
            for x in onebits(m):
                link[x].append((i,m,tab))
    candidates={0:[1,vector]}
    reached={}
    for i,(levels,sets) in enumerate(tables):
        viable={}
        L.add("candidates",len(candidates))
        for x,(seed,w) in candidates.items():
            cost=min(w) if (old^t.opt^x) else 0
            good=sets[bisect_right(levels,h-cost)]
            if good&seed:
                viable[x]=flood(seed,good),cost,w
        L.add("retained",len(viable))
        if L["retained"]>150000:raise OverflowError
        candidates={}
        for x,(count,cost,w) in viable.items():
            reached[x]=(count,cost)
            d=old^t.opt^x
            for u in onebits(t.opt^x):
                y=x|u
                if y in candidates:
                    candidates[y][0]|=count
                else:
                    q=list(w)
                    L.add("terms",len(link[u]))
                    for k,m,tab in link[u]:
                        q[k]+=tab[(d^u)&m]-tab[d&m]
                    candidates[y]=[count,tuple(q)]
                    if len(candidates)>50000:raise OverflowError
        if not viable:break
    return reached

def counts(data,n):
    buckets=defaultdict(Counter)
    mass=Counter()
    for x,(v,z) in data.items():
        i=x.bit_count()
        for bit in onebits(v):
            j=bit.bit_length()-1
            k=i+j
            buckets[k][i]=min(buckets[k].get(i,BIG),z)
            mass[k]+=1
    return buckets,mass
if __name__=="__main__":
    (a,_),(b,c)=acquire(sys.argv[1])
    ts,curves=make(a,b,c)
    opt,out=outside(curves,Lim())
    for (t,old),rest in zip(ts,out):
        if t.k not in (5,6,7):continue
        L=Lim()
        try:
            data=reverse_slice(t,old,opt,rest,100,232,L)
            B,m=counts(data,100)
            gaps=[min((z+rest[-1-k+i] for i,z in B[k].items()),default=BIG)-opt[-1-k] for k in range(101)]
            print("slice",t.k,dict(L),[m[k] for k in (20,34,45,70,100)],max(gaps),gaps[34],sum(v>0 for v in gaps))
            print("at608",sorted((i,z+rest[-35+i]-opt[-35]) for i,z in B[34].items()))
        except OverflowError:
            print("guard",t.k,dict(L))
