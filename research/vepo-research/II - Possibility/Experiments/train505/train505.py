from circuit501 import *
from fractions import Fraction

def scores(t,m,g,v,N,w):
    # One unit is 1/(2 * number of worlds).
    V={t.index[s]:row for s,row in v.items() if s in t.profile}
    @cache
    def weights(mask):
        w.charge('rows',mask.bit_count())
        z=Counter()
        for b in bits(mask):
            w.charge('terms',len(V[b]))
            z.update(V[b])
        return z,z[0]+sum(z.values()),2*sum(z.values())
    def obs(mask,scope,xs):
        z,avg,new=weights(mask)
        val=avg*len(xs)
        w.charge('obs',len(xs)*scope.bit_count())
        val+=sum(z[b]*(2*sum(bool(x&b) for x in xs)-len(xs)) for b in bits(scope))
        return val,avg*len(xs),new*len(xs)
    def multiplier(scope):return 1<<(N-scope.bit_count())
    def total(mask,scope=0,x=0):
        return [a*multiplier(scope) for a in obs(mask,scope,[x])]
    base=total(t.sample)
    if not t.fixed:
        zero=one=0
        for a,b in m.logic.values():zero|=b;one|=a
        if not zero&one:
            lost=total(t.sample,zero|one,one)
            base=[a-b for a,b in zip(base,lost)]
    for b in bits(t.sample&(t.fixed|t.optional)):
        valid=total(b)
        if b in m.logic:
            old,new=m.logic[b]
            assert not old&new
            lost=total(b,old|new,old)
            valid=[a-b for a,b in zip(valid,lost)]
        base=[a+(t.n-1)*b for a,b in zip(base,valid)]
    def opt(q,scope,xs):
        @cache
        def rec(state):
            best=pair=frozen=None
            w.charge('options_visited',len(g[state]))
            for j,ch in g[state]:
                a=b=c=d=e=0
                w.charge('arc_visits',len(ch))
                for child in ch:
                    f,h,i,k,l=rec(child)
                    a+=f;b+=h;c+=i;d+=k;e+=l
                if best is None or a<best:best=a
                if pair is None or (b,c)<pair:pair=b,c
                if frozen is None or (d,e)<frozen:frozen=d,e
            y,u,z=obs(state[1],scope,xs)
            return best+y,pair[0]+u,pair[1]+y,frozen[0]+z,frozen[1]+y
        answer=rec(q)
        rec.cache_clear()
        return answer
    rows=[]
    for j,(col,groups) in enumerate(zip(t.columns,m.details)):
        a,b,c=base
        vals=[a,b,a,c,a,a]
        for byte,scope,_,keys in groups:
            bucket=defaultdict(list)
            for x,d in keys.items():bucket[d].append(x)
            scale=multiplier(scope)
            for d,xs in bucket.items():
                r=t.sample&col[byte]&~d
                if not (d and r):continue
                w.charge('classes_seen',1)
                costs=opt((d,r),scope,xs)
                raw=costs[0] if len(xs)==1 else sum(opt((d,r),scope,[x])[0] for x in xs)
                assert raw<=costs[0]<=min(costs[2],costs[4])
                for i,z in enumerate((*costs,raw)):vals[i]+=z*scale
        rows.append(vals)
    joint=min(r[0] for r in rows)
    raw=min(r[5] for r in rows)
    result=[joint,raw]
    for i in (1,3):
        fit,actual=min((r[i],r[i+1]) for r in rows)
        fixedroot=min(r[0] for r in rows if r[i]==fit)
        assert joint<=fixedroot<=actual
        result.extend([fit,actual,fixedroot])
    return result,rows

def main():
    pairs,stable,v=recover()
    w,u=Work(),Work()
    N=len(pairs)
    tot=[0]*8
    def real(x):return Fraction(x,2<<N)
    for t,m in models(pairs,stable,v,w):
        g=graph(t,m,w)
        z,rows=scores(t,m,g,v,N,u)
        if z[0]!=z[1] or z[0]!=max(z[3],z[6]):
            print(t.n,'extra',*[str(real(z[k]-z[0])) for k in (1,3,4,6,7)])
        tot=[a+b for a,b in zip(tot,z)]
    print('totals',*map(real,tot))
    print('relative',*[str(real(a-tot[0])) for a in tot])
    print('work',dict(w),dict(u))
if __name__=='__main__':main()
