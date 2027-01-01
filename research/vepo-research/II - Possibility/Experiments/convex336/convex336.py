from merge334 import *
def closure(G,w):
    cc=components(G,w)
    assert len(cc)==len(G)
    order=[r[0]for r in cc]
    up={i:{i}for i in G}
    dn={i:{i}for i in G}
    for i in order:
        for j in G[i]:
            w.charge("union",len(up[i]))
            up[j].update(up[i])
    for i in reversed(order):
        for j in G[i]:
            w.charge("union",len(dn[j]))
            dn[i].update(dn[j])
    return order,up,dn
def hull(S,up,dn):return set.union(*(up[x]for x in S))&set.union(*(dn[x]for x in S))
def partial(G,rows,L,bad,variant,w):
    for f in (bad[::-1]if variant&2 else bad):
        closed=set()
        while True:
            old={i for i,r in rows.items()if not closed&r and any(f in L[v]for v in r)}
            if len(old)<=1:break
            order,up,dn=closure(G,w)
            if variant&1:order.reverse()
            selected=set()
            left=set();right=set()
            for x in order:
                if x not in old:continue
                w.charge('trial',1,1000000)
                a,b=left|up[x],right|dn[x]
                w.charge('probes',len(a)+len(b))
                if files(set.union(*(rows[y]for y in a&b)),L)<=8:
                    left,right=a,b
                    selected.add(x)
            assert selected
            expected=set.union(*(rows[y]for y in left&right))
            closed.update(expected)
            if len(selected)>1:
                H={v:set(S)for v,S in G.items()}
                v=min(selected)
                for x in selected-{v}:
                    H[v].add(x);H[x].add(v)
                G,rows=condense(H,rows,L,w)
                assert rows[min(left&right)]==expected
    return G,rows
def run(V,C,L,p,q,b):
    rules=rules334(C,b)
    w=Work()
    H,blocks,bad=tie(stars(fixed(p,q,b),V,rules),L,w)
    base=pack(H,blocks,L,w)
    print("base",b,cost(base,L),w,flush=True)
    for j in range(4):
        wk=Work()
        G,rows=partial(H,blocks,L,bad,j,wk)
        R=pack(G,rows,L,wk)
        assert not check(R,V,L,rules)
        print("packed",b,j,cost(R,L),len(G),wk,flush=True)
        yield R
if __name__=='__main__':
    _,_,_,V,C,L=data()
    p,q=plans(V,C,L)
    for b in [0,1,-1]:list(run(V,C,L,p,q,b))
