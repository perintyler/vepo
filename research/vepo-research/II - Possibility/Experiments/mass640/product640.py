from count640 import *
from array import array
from functools import cache
def combined(V,F,q,w,h,ratio=2,pack=7):
    C=simplify_prices(normalize(F),[],w)[0]
    O=order(V,C,w)
    extra=set(O[-(ratio*w['width']+1):])|q.U
    deg=Counter(abs(t) for row in C for t in row)
    P=[i for i in O if i not in extra]
    m=len(P)
    O=P+sorted(extra,key=lambda i:(-deg[i],i))
    rank={i:j for j,i in enumerate(O)}
    w['suffix']=len(extra)
    dag,edges=eliminate_prefix(V,C,O,m,w)
    pool={0:[(None,z) for z in edges]}
    dag.collect(pool)
    edges=[z for _,z in pool[0]]
    N=len(O)
    @cache
    def support(j):
        if not j:return 0
        i,a,b=dag.nodes[j]
        return (1<<(i-m))|support(a[1])|support(b[1])
    @cache
    def qs(u):
        if u<0:return 0
        i,l,r=q.nodes[u]
        return 0 if not i else (1<<(rank[i]-m))|qs(l)|qs(r)
    @cache
    def sub(u,i,b):
        h.charge("cofactors",1,400000)
        if not qs(u)>>i&1:return u
        j,l,r=q.nodes[u]
        if rank[j]==i+m:return r if b else l
        return q.make(j,sub(l,i,b),sub(r,i,b))
    def combine(edges):
        groups=[]
        for z in sorted(edges,key=lambda z:-support(z[1]).bit_count()):
            S=support(z[1])
            w.charge("pack",len(groups))
            choices=[((S&T).bit_count(),-(S|T).bit_count(),i) for i,(T,other) in enumerate(groups)
                     if (not S or S&T) and (S|T).bit_count()<=pack]
            if choices:
                i=max(choices)[2]
                T,other=groups[i]
                groups[i]=(T|S,dag.apply(True,z,other))
            else:groups.append((S,z))
        return [z for T,z in groups]
    edges=combine(edges)
    h.update(factors=len(edges),largest=max((support(j).bit_count() for k,j in edges),default=0))
    memo={}
    def solve(free,edges,u):
        d=1
        while True:
            ids=[]
            units={}
            h.charge("units",len(edges))
            for f,j in edges:
                if not f:return {}
                d*=f
                if not j:continue
                ids.append(j)
                k,a,b=dag.nodes[j]
                if not a[0] or not b[0]:
                    t=k-m
                    if units.setdefault(t,int(not a[0]))!=int(not a[0]):return {}
            if not units:break
            # A unit can be consumed directly only if no earlier factor tests it below its root.
            i=min(dag.nodes[j][0]-m for j in ids)
            if i not in units:break
            x=units[i]
            free&=~(1<<i)
            u=sub(u,i,x)
            edges=[dag.branch((1,j),m+i,x) for j in ids]
        S=qs(u)
        seen=S
        groups=[(S,[],u)] if S else []
        for j in ids:
            mask=support(j)
            seen|=mask
            a=[j];r=-1
            h.charge('split',len(groups))
            for k in range(len(groups)-1,-1,-1):
                T,y,v=groups[k]
                if not mask&T:continue
                groups.pop(k)
                mask|=T
                if len(a)<len(y):a,y=y,a
                a+=y
                if v!=-1:r=v
            groups.append((mask,a,r))
        assert not seen&~free
        d<<=(free^seen).bit_count()
        result={q.nodes[u][1] if u>=0 else ():1} if not S else None
        for mask,a,r in sorted(groups,key=lambda z:(z[2]>=0,len(z[1]))):
            out=rec(mask,sorted(a),r)
            if not out:return {}
            if r==-1:d*=out[()]
            else:result=out
        return {k:d*x for k,x in result.items()}
    def rec(mask,a,u):
        key=(array("I",a).tobytes(),u)
        if key in memo:
            h["hits"]+=1
            return memo[key]
        h.charge("states",1,200000)
        h.charge("cells",len(a)+1,2000000)
        i=(mask&-mask).bit_length()-1
        result=Counter()
        for b in (0,1):
            es=[dag.branch((1,j),i+m,b) for j in a]
            result.update(solve(mask^(1<<i),es,sub(u,i,b)))
        h.charge("cells",len(result),2000000)
        memo[key]=result
        return result
    try:return solve((1<<(N-m))-1,edges,q.root)
    finally:
        support.cache_clear()
        qs.cache_clear()
        sub.cache_clear()
        memo.clear()

def run():
    for p,V,F,G,D in each():
        gc.collect()
        w,h=Work(),Work()
        try:
            q=observed(V,F,G,D,Work())
            out=combined(V,F,q,w,h)
            assert out and all(z and z[2]>=0 for z in out)
            print('result',*p,'joint',out)
        except (RecursionError,OverflowError) as e:print('limit',*p,str(e))
        print('work',*p,dict(w),dict(h))
if __name__=='__main__':run()
