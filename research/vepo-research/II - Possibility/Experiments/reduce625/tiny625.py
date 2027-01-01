from reduce625 import *
from itertools import product
def test():
    rng=Random(625)
    stats=Counter()
    def run(n,C,T,W):
        V=set(range(1,n+1))
        possible={}
        for bits in product((False,True),repeat=n):
            def val(t):return (abs(t)==TRUE or bits[abs(t)-1])==(t>0)
            if all(any(map(val,c)) for c in C):
                possible[bits]=sum(a for t,a in zip(T,W) if all(map(val,t)))
        for lin in (True,False):
            for shrink in (True,False):
                w=Work()
                try:
                    v,x=optimize(V,C,T,W,w,linear=lin,shrink=shrink)
                except Infeasible:
                    assert not possible
                    stats['unsat']+=1
                    continue
                assert v==max(possible.values())==possible[tuple(x[i] for i in sorted(V))]
                stats['ok']+=1
                stats['linear']+=w['linear']
                stats['removed']+=n-w['variables']
        if possible:return max(possible.values())
    assert run(3,[(-1,2),(1,3)],[(2,TRUE),(3,TRUE)],[1,1])==2
    assert run(2,[(-1,2)],[(1,TRUE),(2,TRUE),(1,2)],[1,1,-2])==1
    assert run(2,[],[(1,2)],[-1])==0
    for i in range(320):
        n=1+i%8
        L=list(range(1,n+1))+list(range(-n,0))+[TRUE,-TRUE]
        C=[tuple(rng.choices(L,k=rng.randrange(1,5))) for j in range(rng.randrange(16))]
        T=[tuple(rng.choices(L,k=2)) for j in range(15)]
        W=[rng.randint(-9,9) for j in range(15)]
        run(n,C,T,W)
    print('checked',stats)
if __name__=='__main__':test()
