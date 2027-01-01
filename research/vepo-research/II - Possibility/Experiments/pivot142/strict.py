from pivot2 import *
from rankcuts import dp as oracle
from random import Random
def paths(f,T,j,null,X,w):
    inf=10**12
    @cache
    def memo(x,r):
        w.add('states',1,150000)
        if not x:return 0,1,1
        w.add('scores',len(f.old)+len(f.new),40000000)
        c=f.cost(f.U^x if r else x)
        if c>T:return inf,0,0
        w.add('arcs',x.bit_count(),2000000)
        rows=[memo(x^b,r) for b in bits(x)]
        v=min(row[0] for row in rows)
        return min(inf,v+c),sum(row[1] for row in rows if row[0]==v),sum(row[2] for row in rows)
    best=inf
    ties=count=0
    w.add('lift',len(X)<<null.bit_count(),4096)
    for x in X:
        s=null
        while True:
            a,i,k=memo(x|s,False)
            b,h,g=memo(f.U^j^(x|s),True)
            if a+b<best:best,ties=a+b,0
            if a+b==best:ties+=i*h
            count+=k*g
            if not s:break
            s=(s-1)&null
    memo.cache_clear()
    return best,ties,count

def check(tag,f,test=False):
    w=Cap()
    try:
        T,j,null,X=find(f,w)
        cost,ties,count=paths(f,T,j,null,X,w)
        if test:
            scores=list(map(f.cost,range(f.U+1)))
            assert T==min(max(scores[x],scores[x|j]) for x in range(f.U+1) if not x&j)
            L,K,A,H,_=oracle(f.n,scores)
            assert (L==T)==bool(count)
            if count:assert (K,A,H)==(count,cost,ties)
            ans,peak,_=solve(f,T,j,null,X,Work())
            if peak==T:assert count and ans==cost
            return int(count>0),int(peak==T)
        print(tag,T,cost,ties,count,w['states'],w['arcs'],w['scores'],flush=True)
    except OverflowError as e:
        if test:raise
        print(tag,'cap',e,dict(w),flush=True)
def synthetic():
    m=[3]+[12]*4+[5,6,9,10]*2+[48,96]*8
    f=Data(([[] for _ in m],m,7))
    run('sol',f)
    check('sol',f)
    assert check('sol',f,True)==(1,0)
    rng=Random(14200)
    results=Counter()
    for n in range(2,10):
        for i in range(20):
            m=[rng.randrange(1<<n) for _ in range(9)]
            f=Data(([[] for _ in m],m,n))
            results[check('random',f,True)]+=1
        gc.collect()
    print(results)
if __name__=='__main__':
    synthetic()
    for tag,f,_ in corpus():
        if tag in recent or 120<=int(tag)<=240:check(tag,f)
        gc.collect()
