from fast import *
def test():
    rng=Random(12401)
    from itertools import permutations
    for n in range(2,8):
        for _ in range(10):
            m=[rng.randrange(1<<n) for i in range(6)]
            g=[]
            for v in m:
                guards=[0]+[j*s for j in labels(v) for s in (-1,1)]
                g.append([(rng.randrange(6),rng.choice(guards)) for _ in range(2)])
            f=Family(fixture=(g,m,n))
            L=rng.randrange(f.total+1)
            w=Limited()
            d=Fast(w)
            u=setup2(d,f,L,f.U)
            brute=sum(max(f.cost(x) for x in accumulate(order,or_))<=L for order in permutations(bits(f.U)))
            assert d.lift(u,n)==brute
    for m in [4,8,12]:
        w=Limited()
        d=Fast(w)
        u=1
        for j in range(m):
            u=d.make(1<<(2*j+1),u,d.make(1<<(2*j),0,u))
        assert d.lift(u,m*2)==factorial(m*2)>>m
        print('pairs',m,w)
if __name__=='__main__':
    test()
    for tag in ['513','604','615','021']:
        f,path,L=get(tag)
        b,rel,c=next(boundary(f,plan(tag),L,Counter()))
        lo,avoid,*_=rel
        hi=f.U^avoid
        print(tag,[(a.bit_length(),f.cost(hi^a)-L) for a in bits(hi) if f.cost(hi^a)>L])
