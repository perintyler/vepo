from resfix585 import *
from guarded_reach import Diagram
from random import Random
def read():
    p,R,C,J,H,ix,_=cached()
    T,W,b=price(p)
    data=Path(__file__).parent.parent/'branch598/proof.log'
    assert sha256(data.read_bytes()).hexdigest()=='03de5a3ad1969779665716c0749df249b4a5b3ace4aa971417834ea24d789b07'
    D,nodes,items=json.loads(data.read_text().splitlines()[-1][6:])
    dag=Diagram(len(D))
    for i,l,h in nodes[2:]:
        u=len(dag.nodes)
        assert dag.make(i,l,h)==u
    prices=Counter()
    for t,u in items:
        if pay<=t<TRUE and u:prices[u]+=W[t-pay]
    b+=prices.pop(1,0)
    assert b==ix.loss or any(a>=2 and dag.nodes[a][1] for a in prices)
    return p,D,dag,b,prices,ix
def factors(dag,Q):
    L=[]
    for u,w in sorted(Q.items()):
        S=dag.supports[u]
        if not S:continue
        F={u:w}
        rest=[]
        for T,R in L:
            if S&T:
                S|=T
                F.update(R)
            else:rest.append((T,R))
        L=rest+[(S,F)]
    return sorted(L,key=lambda x:-x[0].bit_count())
class Scalar:
    def __init__(self,dag,w):
        self.w=w
        self.dag=dag
        self.nodes=[(dag.n+1,0,0,0)]
        self.index={}
    def make(self,i,l,h,d):
        if l==h and d==0:return l
        key=i,l,h,d
        if key not in self.index:
            self.w.charge('unique',1,150000)
            self.index[key]=len(self.nodes)
            self.nodes.append(key)
        return self.index[key]
    def build(self,Q):
        w=self.w
        dag=self.dag
        cells=Work()
        @cache
        def visit(key):
            if not key:return 0,0
            cells.charge('memo',len(key),400000)
            w.charge('states',1,200000)
            w.charge('terms',len(key))
            k=min(dag.nodes[u][0] for u,a in key)
            branches=[]
            for t in [1,2]:
                q=Counter()
                for u,a in key:
                    j=dag.nodes[u]
                    q[j[t] if j[0]==k else u]+=a
                z,v=visit(tuple(sorted((u,a) for u,a in q.items() if u>=2 and a)))
                branches.append((z+q[1],v))
            (a,l),(b,h)=branches
            return a,self.make(k,l,h,b-a)
        try:return visit(tuple(sorted(Q.items())))
        finally:
            w['peak']=max(w['peak'],cells['memo'])
            visit.cache_clear()
def main():
    p,D,dag,b,Q,ix=read()
    L=factors(dag,Q)
    print('roots',len(Q),'factors',len(L),Counter(S.bit_count() for S,F in L),'used',sum(S.bit_count() for S,F in L))
    print('top',[(S.bit_count(),len(F),max(dag.supports[u].bit_count() for u in F)) for S,F in L[:12]])
    w=Work()
    a=Scalar(dag,w)
    try:
        for S,F in L:
            t=len(a.nodes)
            z,v=a.build(F)
            b+=z
            if S.bit_count()>2:print('component',S.bit_count(),len(a.nodes)-t,dict(w))
        assert b==ix.loss
    finally:print('total',len(a.nodes),dict(w))
if __name__=='__main__':main()
