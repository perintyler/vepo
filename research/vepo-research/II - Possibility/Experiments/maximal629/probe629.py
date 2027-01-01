from rank629 import *
from apply629 import bdd,orders
from hashlib import sha256
def verify(F,U,x):
    assert not x&~U and all(e&~x for e in F)
    assert union(e&~x for e in F if (e&~x).bit_count()==1)==U^x
def probe(name):
    z=Data(name)
    d,u=check(z)
    v=Work()
    rng=Random(614)
    votes={j:rng.randint(-10,10) for j in sorted(z.label)}
    trade=Counter()
    for j,t in z.label.items():trade[t]+=votes[j]
    o=orders(z.U,z.F,Work())['tree']
    for tag,W in [('all',{}),('max',z.W),('min',{t:-a for t,a in z.W.items()}),('signed',trade)]:
        score,n,get,index=d.query(u,W)
        w=Work()
        print('query',name,tag,score,n)
        assert bdd(z.F,o,W if W else Counter(),w)[1:]==(score,n)
        seen=set()
        for i in sorted({0,n-1,n//2,*[rng.randrange(n) for _ in range(12)]}):
            x=get(i)
            assert x not in seen and index(x)==i
            seen.add(x)
            verify(z.F,z.U,x)
            assert sum(W.get(b,0) for b in bits(x))==score
            S=z.witness(x,v)
            if i==0:
                print("first",name,tag,len(S),sha256(repr(sorted(S)).encode()).hexdigest(),sum(bool(x&t) for t in z.label.values()))
            v['probes']+=1
    print("lift",dict(v))
if __name__=='__main__':
    for name in ["base","ground"]:probe(name)
