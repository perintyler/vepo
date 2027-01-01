from verify631 import *
def graph(o,x,program,w):
    d,u=x
    guards,code,start=program
    inv=inverter(d)
    states=[(0,())]
    ids={}
    @cache
    def copy(g):
        if g<2:return g
        i,l,h=guards.nodes[g]
        return d.make(i,copy(l),copy(h))
    @cache
    def visit(p,z):
        if p==1:
            assert z==0
            return 0
        i,l,h=d.nodes[p]
        assert code[z][0]==i
        arcs=[]
        for f,q in enumerate([l,h]):
            if q:
                g,a,b=code[z][1+f]
                G=copy(g)
                for t,nxt,R in [(0,a,inv(G)),(1,b,G)]:
                    s=d.apply(q,R)
                    if s:arcs.append((f,t,visit(s,nxt)))
        key=o[i-1],tuple(arcs)
        if key not in ids:
            w.charge('states',1,200000)
            w.charge('arcs',len(arcs),2000000)
            ids[key]=len(states)
            states.append(key)
        return ids[key]
    try:return states,visit(u,start)
    finally:
        visit.cache_clear()
        copy.cache_clear()
        inv.cache_clear()
def blocked(diag,seen,w):
    states,u=diag
    @cache
    def pair(p,q):
        if not p:
            assert not q
            return 0
        w.charge("pairs",1,200000)
        i,P=states[p]
        j,Q=states[q]
        assert i==j
        out=-1
        for a,b,t in P:
            for c,d,h in Q:
                w.charge("cross",1)
                if (seen&i and a!=c) or (p==q and t>h):continue
                R=pair(min(t,h),max(t,h))
                if R!=-1:
                    if out<0:out=0
                    out|=R
                    if a==c and b!=d:out|=i
        return out
    try:
        bad=pair(u,u)
        assert bad>=0
        return bad
    finally:pair.cache_clear()
def peel(diag,U,show=True):
    seen=0
    while True:
        w=Work()
        try:
            bad=blocked(diag,seen,w)
        except OverflowError as exc:
            print('limit',exc,dict(w))
            raise
        add=U&~(bad|seen)
        if show:print('step',seen.bit_count(),add.bit_count(),bad.bit_count(),dict(w))
        if not add:return U^seen
        seen|=add
def findings():
    left,right,key,W,A,B=real()
    o,x,y=both(W,A,B)
    target,program=build(o,x,y,W)
    w=Work()
    diag=graph(o,x,program,w)
    print('graph',dict(w))
    return left,right,key,W,o,x,y,program,diag
if __name__=='__main__':
    left,right,key,W,o,x,y,program,diag=findings()
    try:
        stop=peel(diag,union(o))
        print('unresolved',stop.bit_count(),[min(j for j in key if key[j]==b) for b in bits(stop)])
    except OverflowError:pass
