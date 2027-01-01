from floors import Budget, _runs, _product
from random import Random

def allpairs(a,b,w):
    w.charge(len(a)*len(b))
    out=[None]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):
            if out[i+j]==None or out[i+j]<x+y: out[i+j]=x+y
    return out

def monotone(a,b,w):
    w.scans+=len(a)+len(b)
    p,q=list(_runs(a)),list(_runs(b))
    if len(p)==len(q)==1:
        w.scans-=len(a)+len(b)
        return _product(a,b,w)
    if len(p)==1: a,b=b,a
    elif len(q)>1: return allpairs(a,b,w)
    out=[None]*(len(a)+len(b)-1)
    def rec(left,right,x,y):
        if left>right: return
        k=(left+right)//2
        start,stop=max(x,k-len(b)+1),min(y,k)
        assert start<=stop
        w.charge(stop-start+1)
        winner=max(range(start,stop+1),key=lambda i:a[i]+b[k-i])
        out[k]=a[winner]+b[k-winner]
        rec(left,k-1,x,winner)
        rec(k+1,right,winner,y)
    rec(0,len(out)-1,0,len(a)-1)
    return out

if __name__=='__main__':
    rng=Random(124)
    def sample(n,concave):
        x=[rng.randrange(-5,10) for _ in range(n)]
        if concave: x.sort(reverse=True)
        for i in range(1,n): x[i]+=x[i-1]
        return x
    work=Budget(max_candidates=2000000)
    for _ in range(496):
        a,b=(sample(rng.randint(1,48),rng.randrange(2)) for _ in range(2))
        assert allpairs(a,b,work)==_product(a,b,work)==monotone(a,b,work)
    for b in ([0,-2,-2,-4]*12,[-j*j for j in range(48)]):
        a=[-j-j%2 for j in range(48)]
        costs=[]
        for fn in [allpairs,_product,monotone]:
            u=Budget()
            z=fn(a,b,u)
            if costs: assert z==expected
            else: expected=z
            costs.append(u.candidates)
        print('adversary',costs)
    print('random comparisons',work.candidates)
