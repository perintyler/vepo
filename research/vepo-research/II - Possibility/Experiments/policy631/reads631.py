from verify631 import *
def scan(o,x,program,w):
    d,u=x
    guards,code,start=program
    @cache
    def visit(p,state):
        if p==1:
            assert not state
            return Counter({0:1})
        i,l,h=d.nodes[p]
        j,a,b=code[state]
        assert i==j
        w.charge("states",1,200000)
        costs=Counter()
        def follow(q,g,left,right,depth):
            if not q:return
            w.charge('route',1)
            if g<2:
                for k,n in visit(q,right if g else left).items():costs[k+depth]+=n
                return
            k,r,s=guards.nodes[g]
            w['distance']=max(w['distance'],k-i)
            follow(d.apply(q,d.literal(-k)),r,left,right,depth+1)
            follow(d.apply(q,d.literal(k)),s,left,right,depth+1)
        if l:follow(l,*a,0)
        if h:follow(h,*b,0)
        w.charge("cells",len(costs),2000000)
        return costs
    try:return visit(u,start)
    finally:visit.cache_clear()
if __name__=='__main__':
    left,right,key,W,A,B=real()
    o,x,y=both(W,A,B)
    target,program=build(o,x,y,W)
    w=Work()
    costs=scan(o,x,program,w)
    assert sum(costs.values())==258928391271481344
    print("reads",sorted(costs.items()),sum(i*k for i,k in costs.items())/sum(costs.values()),dict(w))
