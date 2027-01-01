from data647 import *
from repair_rules import holds,toggle
from proof636 import model
from itertools import combinations
from math import prod

def pareto(points):
    return {p:s for p,s in points.items() if not any(q!=p and all(a<=b for a,b in zip(q,p)) for q in points)}
def costs(K,x,s):
    y=toggle(x,s)
    changed=[(p,n) for p,j,r,g,n,_ in K if (holds(x,r) and holds(x,g))!=(holds(y,r) and holds(y,g))]
    return (len(s),len({p for p,n in changed}),sum(n for p,n in changed))
def groups(rows):return set().union(*(scope(r) for r in rows))
def local(C,D,K,H):
    # Upper and lower costs coincide if every affected chunk is unconditional
    # except for the switch, and the feasible choices ignore the rest.
    assert not groups(D.values())&H
    usage=defaultdict(list)
    for path,j,r,g,n,_ in K:
        if scope((r,g))&H:
            assert r==TRUE and abs(g) in H
            usage[abs(g)].append((path,n))
    assert set(usage)==H
    return usage
def certificate(p,F,G,D,K):
    w=Work()
    Q,free,c=event(F,G,D,w)
    e=local(F,D,K,free)
    assert not free&groups(F)
    assert all(len(r)==1 for r in e.values())
    prior=set()
    for u,v in G[2:]:
        a,n=e[abs(u)][0]
        b,m=e[abs(v)][0]
        assert a==b and a not in prior and n!=m
        prior.add(a)
    h=-c[0]
    t=c[1]
    P=search(F,D,G,w)[0][0][1]
    assert t in P and len(P)==2
    z,=set(P)-{t}
    assert z>0 and refuted(F,[(t,-z)],w)[0]
    base=[(a,g,n) for a,_,r,g,n,_ in K if r==TRUE and abs(g) in {h,t,z}]
    parent=base[0][0]
    assert base==[(parent,-t,1052),(parent,h,1055),(parent,z,29)] and parent not in prior
    child=[(a,g,n) for a,_,r,g,n,_ in K if r==h]
    path=child[0][0]
    assert path not in prior|{parent} and all(a==path and n>=25 for a,g,n in child)
    assert sum(n==25 for a,g,n in child)==1
    assert refuted(F,[(h,-t)+tuple(-g for a,g,n in child)],w)[0]
    covered=groups([c,P])
    other=[(a,r,g,n) for a,_,r,g,n,_ in K if scope((r,g))&covered]
    assert len(other)==len(base)+len(child)
    # Losing a true observed conjunction containing h is irreversible.
    assert all(h in row for row in D.values() if h in scope(row))
    # Any positive requirement on h corresponds to an active external chunk.
    forcing=[]
    for row in F:
        if h not in row:continue
        pair=sorted(-i for i in row if i!=h)
        proofs=[(a,n) for a,_,r,g,n,_ in K if sorted((r,g))==pair and a not in prior|{path,parent} and n>=1]
        assert proofs
        forcing.append((pair,min(n for _,n in proofs)))
    print("core",p,h,t,z,parent,path,len(child),sorted(set(n for _,g,n in child)),forcing,dict(w))
    return Q,e,h,t,z,child
def policy(x,G,F,D,K,facts):
    Q,e,h,t,z,child=facts
    s=set()
    for c in G[2:]:
        if not valid(x,[c]):s.add(min(scope(c),key=lambda i:e[i][0][1]))
    choices=[s]
    if not valid(x,[G[0]]):
        choices=[s|{t,z}]
        if valid(x,Q):choices.append(s|{h})
    out={}
    for edit in choices:
        y=toggle(x,edit)
        assert valid(y,F+G) and labels(y,D)==labels(x,D)
        out[costs(K,x,edit)]=sorted(edit)
    assert pareto(out)==out
    return out

def star(p,V,F,G,D,K):
    w=Work()
    H=groups(G)
    pivot,=set.intersection(*(set(c) for c in G)) if len(G)>1 else {G[0][0]}
    assert pivot<0 and all(len(c)==2 for c in G)
    other=H-{abs(pivot)}
    # Equivalences must move together. A costly alternative can be discarded.
    equiv={}
    for t in other:
        eq={-u for u in V if (-t,u) in F and (-u,t) in F}
        equiv[t]={t}|set(map(abs,eq))
    L=set().union(*equiv.values())|H
    usage=local(F,D,K,L)
    assert len({a for pairs in usage.values() for a,n in pairs})==1
    W={i:sum(n for a,n in items) for i,items in usage.items()}
    assert all(abs(pivot) not in scope(r) for r in F)
    threshold=W[-pivot]
    cheap={i for i in other if sum(W[u] for u in equiv[i])<threshold}
    change=set().union(*(equiv[i] for i in cheap))
    assert all(refuted(F,[(i,-j),(-i,j)],w)==[True,True] for i in cheap for j in equiv[i])
    assert all(any(-t in c for t in c) or any(t in c for t in change) for c in F if scope(c)&change)
    assert all(c[1]>0 for c in G)
    # On each possible violation pattern the greater-cost case is dominated
    # by the pivot alone. In the cheaper case all required switches can rise.
    opt=Counter()
    for k in range(1,len(other)+1):
        for bad in combinations(sorted(other),k):
            edits=set().union(*(equiv[i] for i in bad))
            n=sum(W[t] for t in edits)
            if n<threshold:
                assert set(bad)<=cheap
                for row in F:
                    if any(-t in row for t in edits):
                        assert any(t in row for t in edits)
                opt[len(edits),n]+=1
    print('star',p,pivot,W,equiv,threshold,opt,dict(w))
if __name__=='__main__':
    for p,V,F,G,D,K in data():
        if p[0]!=16:
            star(p,V,F,G,D,K)
            continue
        facts=certificate(p,F,G,D,K)
        Q,e,h,t,z,child=facts
        for mask in [[],[1,2,3]]:
            for take in [25,46]:
                g,=[g for path,g,n in child if n==take]
                units=[g if u==g else -u for path,u,n in child]
                for i,c in enumerate(G[2:],1):units.extend([-u for u in c] if i in mask else list(c))
                w=Work()
                x=model(V,F+Q,tuple(-u for u in units),[],w)
                if x is None:
                    print('unavailable',p,mask,take)
                    continue
                print("trade",p,mask,take,policy(x,G,F,D,K,facts),dict(w))
