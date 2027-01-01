"""Square grid lower family, fan and degree bounds checked explicitly."""
from collections import Counter
from math import inf
from ancestor_color import World, Kind, score


def family(r):
    h=r.bit_length()-1
    assert r==1<<h and r>=2
    k=r*r
    m=r+4*h+10
    g={v:[] for v in range(2*k+1)}
    tips=list(range(k+1,2*k+1))
    def node():
        n=len(g)
        g[n]=[]
        return n
    def join(a,b,length=1):
        assert length>0
        for _ in range(length-1):
            t=node()
            g[a].append(t)
            a=t
        g[a].append(b)
    def tree(d,reverse=False):
        root=node()
        layer=[root]
        for _ in range(d):
            nxt=[]
            for x in layer:
                for _ in range(2):
                    y=node()
                    join(y,x) if reverse else join(x,y)
                    nxt.append(y)
            layer=nxt
        return root,layer
    dispatch=[]
    for tip in tips:
        root,out=tree(2)
        join(tip,root)
        dispatch.append(out)
    for parity in (0,1):
        terminals=[]
        for i in range(k):
            root,ports=tree(2,True)
            join(root,i)
            terminals.append(ports)
        ua,u=tree(2*h,True)
        join(ua,k,m-4-2*h)
        entry,ins=tree(2*h,True)
        exit_,outs=tree(2*h)
        join(entry,exit_,r+3)
        for j in range(k):
            if j%2==parity:
                join(dispatch[j][2],ins[j])
                join(dispatch[j][3],u[j])
                if j:
                    join(tips[j],terminals[j-1][3])
            join(outs[j],terminals[j][2])
        for dim in [0,1]:
            send=[]
            receive=[]
            for a in range(r):
                src,up=tree(h,True)
                split,fwd=tree(h)
                join(src,split,r)
                send.append(fwd)
                dest,back=tree(h,True)
                end,down=tree(h)
                join(dest,end)
                receive.append(back)
                for b in range(r):
                    j=(a*r+b) if dim==0 else (b*r+a)
                    if j%2==parity:
                        join(dispatch[j][dim],up[b])
                    join(down[b],terminals[j][dim])
            for a in range(r):
                for b in range(r):
                    if a!=b:
                        join(send[a][b],receive[b][a])
    # Counted lengths include the extra edges from dispatcher to tree and
    # from the destination aggregation root to its fan-out.
    return World(g,{i:int(i==k) for i in g}),tips,m


def verify(r):
    w,I,m=family(r)
    counts=Counter(v for parents in w.parents.values() for v in parents)
    assert max(counts.values())<=2 and max(map(len,w.parents.values()))<=2
    k=r*r
    rows=[w.distances(t) for t in I]
    common=[v for v in w.parents if all(d[v]!=inf for d in rows)]
    assert common==list(range(k+1))
    for j,d in enumerate(rows):
        assert d[k]==m,(m,d[k])
        for i in range(k):
            expected=m+1 if i==j else 4 if i==j-1 else m
            assert d[i]==expected,(i,j,expected,d[i])
    x=[1]
    for _ in range(k-1):
        x.append(1+(m-4)*x[-1])
    x.reverse()
    for i in range(k):
        assert sum(n*(d[i]-m) for n,d in zip(x,rows))==1
    assert score(w,I,[(Kind(i),n,0) for i,n in enumerate(x)])==(sum(x)*m,1)
    print(r,k,m,len(w.parents),sum(counts.values()),sum(x).bit_length())
    return 2*sum(counts.values())*k

if __name__=='__main__':
    print('r k m vertices arcs minimum_arity_bits')
    print('upper bound BFS edge visits',sum(verify(r) for r in [2,4,8]))
