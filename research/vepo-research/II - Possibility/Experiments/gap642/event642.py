from topo641 import *
def event(F,G,D,w):
    seq,left=search(F,D,G,w)
    assert not left
    (c,P),(_,skip),*rest=seq
    assert len(P)==2 and not skip and len(rest)==3
    assert refuted(F,[tuple(-t for t in G[1])],w)==[True]
    free=set().union(*(scope(row) for row,t in rest))
    assert len(free)==6
    assert all(len(t)==1 and t[0] in row for row,t in rest)
    assert all(not scope(row)&free for row in F+G[:2]+list(D.values()))
    def opp(t):
        S={abs(t)}
        clauses=[(-i,) for i in c]
        clauses.extend(toggled(row,S) for row in F if S&scope(row))
        for pair in D.values():
            if S&scope(pair):
                clauses.extend([tuple(-v for v in r) for r in (pair,toggled(pair,S))])
        return normalize(clauses)
    # Every trigger really toggles both fallback bits.
    cond=tuple(-t for t in c)
    assert all(refuted(F,[cond+(p,) for p in P],w))
    reach,other=c
    assert reach<0<other and other in P
    assert refuted(F+opp(other),[()],w)==[True]
    return opp(reach),free,c

def scalar(V,C,w,h):
    q=Query()
    q.root=q.make(0,(1,1,0),None)
    return compute2(V,C,q,w,h)[1,1,0]
def main():
    for p,V,F,G,D in each():
        if p[0]!=16:continue
        w,h=Work(),Work()
        print('start',p)
        R,free,c=event(F,G,D,w)
        A=V-free
        units=simplify_units(F+R,w)
        assert units
        fixed,left=units
        print('guard',p,c,sorted(free),R,len(fixed),widths(A-set(map(abs,fixed)),left,Work()))
        try:
            n=scalar(A,F+R,w,h)
            assert n>0
            print('gap',*p,n,64*n)
            if p==(16,8,0):
                cnt=completed(str(Path(__file__).parent.parent/'cut641/topo.log'))[p,'joint']
                assert sum(v for (d,t,r),v in cnt.items() if r)==64*n
        except (OverflowError,RecursionError) as exc:print('limit',p,str(exc))
        print('work',p,dict(w),dict(h))
if __name__=='__main__':main()
