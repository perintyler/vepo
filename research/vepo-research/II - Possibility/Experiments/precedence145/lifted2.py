from poset import *
from order_portfolio import peel
from order_total import Proof,Costs
def loadraw():return json.loads((E145/'raw.json').read_bytes())
def expand(g):
    return Problem([m|unite(g.succ[j] for j in bits(m)) for m in g.a],
                   [m|unite(g.pred[j] for j in bits(m)) for m in g.b],g.n,g.pred)
def cores(g):
    s=Scheduler(list(range(g.n)),g.a,g.b,Budget())
    v,C=peel(s)
    if C:
        best=min(s.forced(C,b)+len(s.pack(C,b)) for b in bits(C))
    else:best=0
    return v,best,C,s.charge.__self__['work']
def area(g,T):
    # A valid order costs at most n*T. Every invalid order incurs strictly more.
    if (g.n*T+1)*len(g.cover)>1000000:return "penalty cap"
    h=g.padded(g.n*T+1)
    w=Work()
    try:
        v,order=Proof(None).segment(Costs(h.old,h.new,w),0,g.U)
        assert g.legal(order)
        p,tot=evaluate(g,list(accumulate(order,or_,initial=0)))
        assert v==tot
        return p,tot,w['states']
    except OverflowError as e:return str(e)
if __name__=='__main__':
    data=loadraw()
    for tag,g,f,r in graphs145():
        h=expand(g)
        prior=data[tag]
        curve=list(accumulate(prior['order'],or_,initial=0))
        assert [g.cost(x) for x in curve]==[h.cost(x) for x in curve]
        T=prior['best'][0]
        a,b=cores(g),cores(h)
        assert max(a[1],b[1])<=T
        print(tag,T,a[:2],b[:2],b[2].bit_count(),b[3],area(g,T),flush=True)
