from joint576 import *
from final577 import tables,solve,compile_dd,check as evaluate
def clean():
    blocks=tables()
    T=blocks[0][1]
    for s,(d,m) in T.items():T[s]=(d,m&~((1<<408)|(1<<409)))
    return blocks
def main():
    args=endpoints()
    p,C,J,x,y,u,v=args
    blocks=clean()
    U=[(frozenset(H),{frozenset(j for k,j in enumerate(H) if s>>k&1):z for s,z in tab.items()}) for H,tab in blocks]
    joint(*args,U)
    w=Work()
    H,tab=blocks[0]
    optimum=solve(tab,2,9,w)[0]
    assert optimum[0]==21
    n=0
    for L,T in blocks:
        order=([j for j in optimum[1] if j>=0] if L==H else [0])
        dd=compile_dd(T,order,2)
        assert dd[0][:2]==(0,0)
        n+=len(dd[1])-1
        assert all(evaluate(dd,s)==T[s] for s in T)
    assert n==21
    print('optimal',n,dict(w))
    w=Work()
    for i,j in enumerate(H):
        r,g=p.chunks[j][2:4]
        for k,h in enumerate(H):
            if k==i or tab[1<<i][0]!=tab[1<<i|1<<k][0]:continue
            K=C+soft(r,g,True)+soft(*p.chunks[h][2:4],False)
            unit=simplify_units(K,w)
            print('implies',j,h,unit is None)
    print('up',dict(w))
if __name__=='__main__':main()
