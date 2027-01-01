from route221 import *
from functools import cache

def verify(series):
    for (t,n,g,R,C),(tag,(J,cert)) in zip(fixtures(),saved(),strict=True):
        if t=='604':break
    assert tag==t=='604'
    A=Model(n,g,R,Work())
    assert len(A.B)==2
    def test(rows):
        assert sum(a for a,b in rows)==0 and rows
        for a,b in rows:
            assert a and 0<=b<1<<n
            assert a*(value(R,A.B[0],b)-value(R,A.B[1],b))>0
        return sum(1<<i for i,p in enumerate(A.labels)if sum(a for a,b in rows if b&p))
    edges=[]
    for D,Z in cert:
        assert test([(s,A.batch(x))for s,x in zip((1,-1),Z)])==D
        edges.append(D)
    for line in series:
        if line.startswith('cut'):
            _,mask,rest=line.split(' ',2)
            d=test(json.loads(rest))
            assert d==int(mask)
            edges.append(d)
        elif line.startswith('yes'):
            _,m,s=line.split()
            W=json.loads(s)
            assert all(type(v)==int for v in W)and len(W)==A.d.n+1
            h=sum(1<<i for i,z in enumerate(W[1:])if z)
            assert h==int(m)
    assert all(D&h for D in edges)and h.bit_count()==len(edges)
    assert all(a&b==0 for a,b in combinations(edges,2))
    print('independent cuts',len(edges),'max abs',max(map(abs,W)),'sum abs',sum(map(abs,W)))
    for t,sign in zip(A.loss,(1,-1)):
        @cache
        def rec(i,r):
            if r==0:return None
            if i==len(W):return 0,0
            result=[]
            for j,node in enumerate(branch(A.d,r,i)):
                out=rec(i+1,node)
                if out!=None:result.append((out[0]+j*sign*W[i],out[1]|(j<<(i-1))))
            return min(result)
        v,m=rec(1,t)
        b=A.batch(m)
        assert sign*(value(R,A.B[0],b)-value(R,A.B[1],b))>0
        assert v+sign*W[0]==sign*(W[0]+sum(W[i+1]for i,p in enumerate(A.labels)if p&b))>0
        print('margin',sign,v+sign*W[0],rec.cache_info(),b)
        rec.cache_clear()
    return A,R,W
if __name__=='__main__':verify(Path(__file__).with_name("sparse.log").read_text().splitlines())
