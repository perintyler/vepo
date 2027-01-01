from synth631 import *
from narrow630 import compare,transform
from proof630 import lift,best
def certify(o,x,y,W,target,program,w):
    d,u=x
    e,v=y
    guards,code,start=program
    nodes,(base,r)=target
    b=Diagram(len(o))
    inv=inverter(b)
    @cache
    def copy(d,t):
        if t<2:return t
        i,l,h=d.nodes[t]
        return b.make(i,copy(d,l),copy(d,h))
    @cache
    def rec(p,q,t,z):
        if p==1:
            assert q==1 and not t and not z
            return (0,0,1,0)
        w.charge("verify",1,200000)
        i,l,h=b.nodes[p]
        j,s,a=e.nodes[q]
        k,L,H=nodes[t]
        assert i==j==code[z][0]<=k
        if k>i:L=H=(0,t)
        count=0
        lo,hi,probe=100000,-100000,0
        for f,(src,(c,m)) in enumerate([(l,L),(h,H)]):
            if not src:continue
            g,left,right=code[z][1+f]
            guard=copy(guards,g)
            for flag,dest,when,nxt in [(0,s,inv(guard),left),(1,a,guard,right)]:
                cond=b.apply(src,when)
                if not cond:continue
                assert dest and nxt!=None
                x0,x1,N,Q=rec(cond,dest,m,nxt)
                shift=W[o[i-1]]*(f!=flag)-c
                lo=min(lo,x0+shift)
                hi=max(hi,x1+shift)
                count+=N
                probe=max(probe,Q+(g>1))
        return lo,hi,count,probe
    try:
        lo,hi,count,probe=rec(copy(d,u),v,r,start)
        assert lo==hi==base
        print("verified",count,lo-base,hi-base,probe,len(b.nodes),len(b.ops),dict(w))
        return count
    finally:
        rec.cache_clear()
        inv.cache_clear()
        copy.cache_clear()
def confirm():
    left,right,key,W,A,B=real()
    o,x,y=both(W,A,B)
    target,program=build(o,x,y,W)
    reference=transform(o,x,y,W,Work())
    assert reference==target
    n=certify(o,x,y,W,reference,program,Work())
    H,get,clear=compare(o,x,reference,Work())
    assert n==sum(H.values())==258928391271481344
    work=Work()
    calls=0
    for cost,N in H.items():
        for i in sorted({0,N-1,N//2}):
            X=get(cost,i)
            Y,visits=evaluate(o,X,program)
            calls=max(calls,visits)
            score,Z=best(o,y,W,X,0,work)
            assert score==sum(W[t] for t in bits(X^Y))==cost
            lift(left,key,X,work)
            lift(right,key,Y,work)
            work["probes"]+=1
    print("checked",calls,dict(work))
    clear()
if __name__=="__main__":confirm()
