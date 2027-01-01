from joint import *
from itertools import combinations_with_replacement,combinations
from functools import lru_cache
def setup(rows,E,Q,V,w):
    bound=suffix(rows,E,Q,w)
    @lru_cache(None)
    def offers(i,k,m):
        row=rows[i]
        p=next((n for c,f,n in row if n),0)
        ans=[]
        for h in sorted({min(k,p)}|{j for j in range(m) if j<=min(k,p) and k-j<=row[-1][2]-p},reverse=True):
            local=[]
            for lost in range(m+1):
                opts=[]
                for c,f,n in row:
                    x=f+(max(0,h-lost)+min(k-h,n-p) if n else 0)
                    if not opts or x>opts[-1][1]: opts.append((c,x))
                local.append(tuple(opts))
            ans.append((h,tuple(local)))
        return ans
    def search(attacks):
        limit(w,'groups',1,5000)
        counts=[tuple(s.count(i) for s in attacks) for i in range(len(rows))]
        def advance(keys,opts,i,q):
            extra=bound[i+1]
            best={}
            limit(w,'ops',len(keys)*len(opts),140000000)
            for e,v in keys:
                for c,x in opts:
                    if c>e: break
                    y=(v+x-1)//x
                    if y<=extra[e-c][q] and y<best.get(e-c,V+1):best[e-c]=y
            out=[]
            for e in sorted(best,reverse=True):
                if not out or best[e]<out[-1][1]:out.append((e,best[e]))
            return tuple(out)
        @lru_cache(maxsize=90000)
        def visit(i,q,fronts):
            if i==len(rows):return ()
            limit(w,'states',1,2000000)
            if w['states']%1024==0:assert resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024)<228*1024**2
            losses=counts[i]
            for k in range(min(q,rows[i][-1][2])+1):
                for h,t in offers(i,k,max(losses)):
                    new=[]
                    for f,d in zip(fronts,losses):
                        z=advance(f,t[d],i,q-k)
                        if not z:break
                        new.append(z)
                    else:
                        child=visit(i+1,q-k,tuple(new))
                        if child is not None:return ((k,h),)+child
        ans=visit(0,Q,(((E,V),),)*len(attacks))
        visit.cache_clear()
        return ans
    return search
if __name__=='__main__':
    data=load()
    rows=[data[p] for p in roster(data)]
    w=Counter()
    search=setup(rows,20,81,V,w)
    tests=list(combinations_with_replacement(range(3),2))
    try:
        for attacks in combinations(tests,2):
            ans=search(attacks)
            print(attacks,ans and ans[:16],w,flush=True)
    finally: print(w)
