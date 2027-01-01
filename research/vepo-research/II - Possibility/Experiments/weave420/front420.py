from weave420 import *
from functools import lru_cache

def forwards(ts,opt,order,depth,h,width,groups):
    base=sequence(order[:-depth],ts)[-1]
    tail=order[-depth:]
    links=defaultdict(list)
    for j,(i,b) in enumerate(tail):links[i].append((1<<j,b))
    M={i:sum(a for a,b in z) for i,z in links.items()}
    L=Lim()
    @lru_cache(None)
    def cost(i,y):
        t,old=ts[i]
        d=old^t.opt^sum(b for a,b in links[i] if not a&y)
        L.add("terms",sum(map(len,t.costs)))
        return t.choose(d)[0]
    region=sum(m for i,m in M.items() if ts[i][0].k in groups)
    Q={0:(base,())}
    for j in range(1,depth+1):
        pool={}
        for x,(v,path) in Q.items():
            for i,m in M.items():
                y=x&m
                w=v-cost(i,y)
                for b in onebits(m^y):
                    q=x|b
                    L.add("edges",1)
                    if q in pool:continue
                    z=w+cost(i,y|b)
                    if z<=opt[j-depth-1]+h:
                        pool[q]=z,path
        if not pool:
            print("failure",width,groups,j,dict(L))
            return
        top=sorted(pool,key=lambda a:(pool[a][0],a))
        if len(top)>width and region:
            first={}
            for x in top:first.setdefault(x&region,x)
            top=list(dict.fromkeys(list(first.values())[:width//2]+top))
        Q={}
        for q in top[:width]:
            z,path=pool[q]
            prev=path[-1] if path else 0
            assert (q^prev).bit_count()==1
            Q[q]=(z,path+(q,))
    z,path=next(iter(Q.values()))
    seq=[tail[(q^x).bit_length()-1] for q,x in zip(path,(0,)+path)]
    final=order[:-depth]+seq
    assert sorted(final)==sorted(order)
    print("upper",width,groups,score(ts,opt,final),dict(L))
    return final
if __name__=="__main__":
    (a,_),(b,c)=acquire(sys.argv[1])
    ts,curves=make(a,b,c)
    opt,out=outside(curves,Lim())
    q=saved(ts)
    print("peak outside",max(v-w for v,w in zip(sequence(q,ts)[:-100],opt)))
    for w,g in [(32,[]),(96,[5,7]),(256,[5,6,7]),(512,[5,7])]:
        s=forwards(ts,opt,q,100,270,w,g)
        if s:
            print("order",json.dumps([ts[i][0].keys[b.bit_length()-1].decode() for i,b in s]))
            break
