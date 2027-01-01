from conditional import *
def half(f,L,b,lo,hi):
    g,h=orientations(f)
    A=frontier(g,hi)
    B=bk.Solver(h,'dynamic')
    free=hi^lo
    best=(10**12,)
    sub=free
    while True:
        x=lo|sub
        y=f.U^(x|b)
        right=B.split(f.U,B.data,f.U^y,0)
        assert f.cost(x)==L and h.cost(y)==f.cost(x|b)
        for j,(v,t,u) in enumerate(right):
            assert h.cost(u)==h.total-v and u.bit_count()==j and not u&~y
        val=sum(t[0] for t in A[:x.bit_count()])+L+sum(h.total-v for v,t,u in right)
        best=min(best,(val,x.bit_count(),x))
        if not sub:break
        sub=(sub-1)&free
    return best,B.w
if __name__=='__main__':
    for tag,path in inputs():
        f,_,L=get(tag)
        try:
            result=[]
            for b,rel,c in boundary(f,plan(tag),L,Counter()):
                lo,avoid,*_=rel
                result.append(half(f,L,b,lo,f.U^avoid))
            best=min(t[0] for t in result)
            upper=sum(map(f.cost,path))
            assert best[0]<=upper
            print('bound',tag,best,upper,round(1-best[0]/upper,5),result[0][1],flush=True)
        except OverflowError as ex:print('cap',tag,ex,flush=True)
