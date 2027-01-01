from cases import *
from design95 import solve
from functools import reduce
from operator import xor,or_
C=[15,23,77,95,11,125,116,99]
M=bit(104)|bit(121)|bit(133)
F=bit(10)|bit(62)
def prepare():
    H,req,hard=trial(C,defaults)
    print('hard',[(i,z.bit_count(),force,labels(e),labels(f)) for i,z,force,e,f in hard])
    assert all((e,f)==(M,F) for i,z,force,e,f in hard)
    small=[(e,f) for e,f in sorted(req) if (e,f)!=(M,F)]+[(M^b,F) for b in bits(M)]
    w=Counter()
    rows=solve(H,small,w)
    assert all(ok(e,f,rows,w) for e,f in small)
    assert w['pivots']<20000000
    print('verified',w)
    return hard,rows
class Functions:
    def __init__(self,d):self.d=d
    @cache
    def support(self,v):
        if v<=1:return 0
        j,l,h=self.d.node[v]
        return bit(j)|self.support(l)|self.support(h)
    def cube(self,mask,values):
        v=1
        for j in reversed(labels(mask)):
            v=self.d.mk(j,0,v) if bit(j)&values else self.d.mk(j,v,0)
        return v
    def control(self,z):
        v=0
        for b in bits(z):
            j=b.bit_length()-1
            x=sum(bit(t) for i,t in enumerate(C) if j>>i&1)
            v=self.d.op(v,self.cube(sum(map(bit,C)),x),True)
        return v
    def parity(self,mask):
        u,v=0,1
        for i in reversed(labels(mask)):
            u,v=self.d.mk(i,u,v),self.d.mk(i,v,u)
        return u
    @cache
    def proj(self,v,P):
        if v<=1:return v
        i,l,h=self.d.node[v]
        a,b=self.proj(l,P),self.proj(h,P)
        if P&bit(i):return self.d.mk(i,a,b)
        return self.d.op(a,b,True)
    @cache
    def weight(self,v):
        if v<=1:return v<<self.d.n
        i,l,h=self.d.node[v]
        return (self.weight(l)+self.weight(h))//2
    def count(self,v,P):
        z=self.proj(v,P)
        a,b=divmod(self.weight(z),1<<(self.d.n-P.bit_count()))
        assert b==0
        return a
def compute(root):
    hard,forms=prepare()
    d,g,r,p,H,E,f=load()
    funcs=Functions(d)
    parity=M^reduce(xor,(forms[b] for b in bits(M)))
    assert not parity&F
    guard=0
    P=0
    miss=0
    for i,z,force,e,f in hard:
        v=funcs.control(z)
        if force:v=d.op(v,d.mk(79,0,1),False)
        for b in bits(M):
            assert not funcs.support(p[i][b])&F
            v=d.op(v,p[i][b],False)
        guard=d.op(guard,v,True)
        u=r[i][3]
        P|=u
        print('root',r[i][0],u.bit_count(),labels(funcs.support(v)&~u),v,funcs.count(v,u))
    assert not P&F
    miss=d.op(guard,funcs.parity(parity),False)
    count=funcs.count(miss,P)
    print('projection',P.bit_count(),'parity outside',labels(parity&~P),'gap',count,math.log2(count),count/4981996002116168838264600729642598400)
    print('guards',labels(funcs.support(guard)),funcs.count(guard,P),d.stats())
    (root/'proof.json').write_text(json.dumps([forms,hard,d.node,P,guard,miss]))
if __name__=='__main__':compute(Path(sys.argv[1]))
