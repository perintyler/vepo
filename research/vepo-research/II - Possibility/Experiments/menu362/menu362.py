from scope356 import cases
from anchor358 import replay,eliminate,breadth,Work
from refine350 import refine
from cuts340 import regions
H=[[-1247],[-211],[-125],[122],[205],[1240],[1427],[1599],[-1426],[-213],[-16,-19,-20,-21,-26],[48],[204,206,217,220]]
def run():
    key,V,C,rep,R,L,*_=next(r for r in cases()if r[0]=='global'and len(r[1])==2183)
    w=Work()
    A,F=refine(L,R,w,7,set(L),set())
    assert breadth(A,L)<=7
    print('direct',len(F),w)
    u,q,s=eliminate(L,R,1,(1,-1),Work())
    assert not q and replay(L,R,1,s,Work())==(u,q)
    print('immobile',[(i,sorted(L[i]))for i in sorted(u)])
    wk=Work()
    P=H
    def test(T,hints):
        plan=[(1 if row[0]>0 else -1,set(map(abs,row)))for row in T]
        try:B,Q=replay(L,R,2,plan,Work())
        except AssertionError:return None
        labels={v:L[v]for v in B}
        seeds={t&B for t in hints if len(t&B)>1}
        assert all(breadth(t,labels)<=2 for t in seeds)
        w=Work()
        A,F=refine(labels,Q,w,2,B,seeds)
        wk.charge('total',w['read'])
        n=breadth(A,labels)
        print('test',sum(map(len,T)),len(seeds),len(F),len(A),n,w['read'],flush=True)
        return n<=2,A,F,Q
    good,A,F,Q=test(P,set())
    parts=regions(A,Q,Work())
    seeds={frozenset(p)for p in parts}
    print('hints',sorted(sorted(p)for p in seeds))
    ok,*_=test(P,seeds)
    if not ok:return
    for t in sorted(H,key=len):
        if wk['total']>=30000000:break
        proposal=[r for r in P if r!=t]
        outcome=test(proposal,seeds)
        if outcome and outcome[0]:
            print('drop',t);P=proposal
    print('plan',sum(map(len,P)),P,wk)
if __name__=='__main__':run()
