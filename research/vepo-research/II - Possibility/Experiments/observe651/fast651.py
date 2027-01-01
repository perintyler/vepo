from graph650 import *

def slim(part,w):
    V,C,G,D,K,P,plan=part
    gates=[g for g in G if any(g in bad for bad in plan)]
    tab={}
    full=set().union(*(scope(g) for g in G))
    needed=set().union(*(scope(g) for g in gates))
    for bad,edits in plan.items():
        old=C+[g for g in G if g not in bad]+[(-t,) for g in bad for t in g]
        X=unit(old,set(),w)
        assert X is not None
        tab[bad]=[]
        for M in sorted(edits,key=lambda m:(len(m),sorted(m))):
            w.charge('scanpart',len(C)+len(G)+len(D)+len(K))
            R={tuple(sorted(set(pins))) for kind,pins,row in threats(C+G,D,M)}
            terms=[(p,e,n) for p,r,n in K if not M.isdisjoint(scope(r)) for e in [r,toggled(r,M)]]
            for r in [*R,*(e for _,e,_ in terms)]:full.update(scope(r))
            R=sorted({tuple(t for t in r if t not in X) for r in R if all(-t not in X for t in r)},key=lambda r:(len(r),r))
            blocked=refuted(old,R,w)
            left=[r for r,b in zip(R,blocked) if not b]
            for r in reversed(left.copy()):
                other=old+[tuple(-t for t in d) for d in left if d!=r]
                if refuted(other,[r],w)[0]:left.remove(r)
            feasible=old+[tuple(-t for t in d) for d in left]
            Y=unit(feasible,set(),w)
            if Y is None:continue
            for r in left:needed.update(scope(r))
            items=[]
            for p,r,n in terms:
                if any(-t in Y for t in r):continue
                e=tuple(t for t in r if t not in Y)
                needed.update(scope(e))
                items.append((p,e,n))
            tab[bad].append((M,left,items))
    w.charge('query_support',len(needed))
    return (gates,tab,P,None),full,needed

def fast(part,x,w):
    G,tab,_,_=part
    bad=tuple(g for g in G if not valid(x,[g]))
    for M,left,items in tab[bad]:
        w.charge('queries',len(left)+len(items))
        if any(all(holds(x,t) for t in r) for r in left):continue
        delta=[(p,n) for p,r,n in items if all(holds(x,t) for t in r)]
        yield M,frozenset(p for p,n in delta),sum(n for p,n in delta)

def index(parts,w):
    if parts is None:return None,set(),set()
    slimmed=[]
    union=set()
    support=set()
    for part in parts:
        small,full,needed=slim(part,w)
        slimmed.append(small)
        union.update(full)
        support.update(needed)
    return slimmed,union,support

def read(parts,x,w):
    if parts is None:return {}
    last={p:j for j,part in enumerate(parts) for p in part[-2]}
    prev={frozenset():{(0,0,0):Node(1)}}
    for j,part in enumerate(parts):
        choices=list(fast(part,x,w))
        following=defaultdict(dict)
        for paid,store in prev.items():
            for M,P,n in choices:
                active=P|paid
                boundary=frozenset(p for p in active if last[p]>j)
                closed=len(active)-len(boundary)
                for (a,b,c),node in store.items():
                    w.charge('arcs',1,400000)
                    w.charge('cells',len(boundary)+len(M)+1,2000000)
                    key=a+len(M),b+closed,c+n
                    if key not in following[boundary]:
                        w.charge('nodes',1,150000)
                        following[boundary][key]=Node()
                    ptr=following[boundary][key]
                    ptr.arcs.append((node,M))
                    ptr.ways+=node.ways
        for paid,options in following.items():
            w.charge('filter',len(options)**2)
            following[paid]={key:v for key,v in options.items() if not any(t!=key and ok(t,key) for t in options)}
            w['boundary']=max(w['boundary'],len(paid))
        prev=following
        w['peak']=max(w['peak'],len(prev))
        if not prev:return {}
    return prev[frozenset()]

if __name__=='__main__':
    from data647 import data
    for p,V,F,G,D,chunks in data():
        K=[(path,(r,g),b) for path,j,r,g,b,_ in chunks]
        w=Work()
        parts=pieces(F,G,D,K,Work())
        idx,H,N=index(parts,w)
        print('support',p,len(V),len(H),len(N),sorted(N),dict(w))
        if p[0]==16:
            for G0,T,P,_ in idx:
                if len(P)>1:
                    for bad,entries in T.items():
                        for M,restr,items in entries:print('table',bad,sorted(M),restr,[(e,n) for p0,e,n in items])
