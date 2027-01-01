from conditional import *
from itertools import permutations
inf=10**12
def bound(f,M,F,L,w,method):
    rows=frontier(f,M)
    subsets=list(sorted(bk.subsets(F)))
    inc={s:f.cost(M|s)-f.cost(M) for s in subsets}
    assert not M&F
    A={}
    for j,(v,c,x) in enumerate(rows):
        B={}
        for s in subsets:
            w['cells']+=1
            w['steps']+=s.bit_count()+1
            assert w['cells']<20000000 and w['steps']<40000000
            value=method(f,M,F,j,s,v,inc[s])
            best=A.get(s,inf) if j else (0 if not s else inf)
            for b in bits(s):best=min(best,B[s^b])
            B[s]=best+value if value<=L else inf
        A=B
    return A,sum(t[0] for t in rows),min(inc.values()),max(inc.values())
def simple(f,M,F,j,s,v,marginal):
    if j==0:return f.cost(s)
    return v+marginal
def compare(tag,method):
    f,_,L=get(tag)
    w=Counter()
    best=(inf,)
    for b,rel,c in boundary(f,plan(tag),L,Counter()):
        lo,avoid,*_=rel
        free=f.U&~(lo|avoid)
        left,right=[bound(g,m,free,L,w,method) for g,m in zip(orientations(f),(lo,avoid^b))]
        a=min((v+right[0][free^s],s) for s,v in left[0].items())
        best=min(best,(a,left[1:],right[1:])) if isinstance(best[0],tuple) else (a,left[1:],right[1:])
    return best,w
def check():
    rng=Random(13301)
    for n in range(2,8):
        for k in range(8):
            m=[rng.randrange(1<<n) for j in range(6)]
            g=[[(rng.randrange(6),rng.choice([0]+[i*t for i in labels(v) for t in [-1,1]])) for j in range(2)] for v in m]
            f=Family(fixture=(g,m,n))
            M=rng.randrange(f.U+1)
            F=f.U^M
            for T in range(1<<n):
                s=T&F
                assert f.cost(T)>=f.cost(T&M)+f.cost(M|s)-f.cost(M)
def run(method):
    for tag,path in inputs():
        try:
            best,w=compare(tag,method)
            upper=sum(map(get(tag)[0].cost,path))
            assert best[0][0]<=upper
            print('lower',tag,best,upper,round(1-best[0][0]/upper,5),w,flush=True)
        except OverflowError as ex:print('cap',tag,ex,flush=True)
if __name__=='__main__':
    check()
    run(simple)
