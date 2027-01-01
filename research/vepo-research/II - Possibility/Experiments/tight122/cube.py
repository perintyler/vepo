from tight import *
from exact import exact
from migration_order import Scheduler,Budget
from math import comb

def test():
    rng=Random(12201)
    checked=0
    for n in range(2,9):
        for _ in range(20):
            m=[rng.randrange(1<<n) for i in range(8)]
            g=[]
            for v in m:
                guards=[0]+[j*s for j in labels(v) for s in (-1,1)]
                g.append([(rng.randrange(8),rng.choice(guards)) for _ in range(2)])
            f=Family(fixture=(g,m,n))
            s=Scheduler(list(range(n)),f.a,f.b,Budget())
            C=rng.randrange(1,1<<n)
            for b in bits(C):
                q=s.pack(C,b)
                L=s.forced(C,b)+len(q)
                w=Counter()
                rel=relations(f,C,b,q,L,w)
                total=0
                for x in range(1<<n):
                    if x&C!=C^b:continue
                    sat=bool(rel and all(not rel[2][u]&~x for u in bits(x)))
                    assert sat==(f.cost(x)<=L)
                    total+=sat
                    checked+=1
                assert total==(sum(counts(f,rel,w)) if rel else 0)
    f=Family(fixture=([[]],[3],128))
    w=Counter()
    r=relations(f,3,2,[],1,w)
    assert sum(counts(f,r,w))==1<<126
    print('checked',checked,w)
if __name__=='__main__':
    test()
    for tag in cases:
        f,path,L=get(tag)
        w=Counter()
        for b,rel,c in boundary(f,plan(tag),L,w):
            lo,avoid,*_=rel
            hi=f.U^avoid
            assert sum(c)==1<<(hi^lo).bit_count()
            a,d,e,h=[exact(f,L,x,z,w) for x,z in [(0,hi),(0,lo),(lo|b,f.U),(hi|b,f.U)]]
            upper=sum(v*factorial(i)*factorial(f.n-i-1) for i,v in enumerate(c))
            print(tag,b.bit_length(),int(a),int(d),int(e),int(h),round(log10(upper),3),w,flush=True)
