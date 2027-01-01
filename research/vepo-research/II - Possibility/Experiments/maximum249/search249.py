from once248 import *

def extend(g,Q,w):
    w.charge('query',len(g.nodes))
    w.charge('query_edges',g.w['compiled'])
    ans=[]
    for i,ch in g.nodes:
        if i<0:
            ans.append(True if all(ans[z]is not None for z in ch)else None)
        else:
            ans.append(next(((a,z)for a,z in ch if Q[i]>>a&1 and ans[z]is not None),None))
    if g.root<0 or ans[g.root]is None:return None
    X=[None]*len(Q)
    stack=[g.root]
    while stack:
        z=stack.pop()
        i,ch=g.nodes[z]
        if i<0:stack.extend(ch)
        else:X[i],r=ans[z];stack.append(r)
    return tuple(X)

def pin(S,i,a):
    return S[:i]+(1<<a,)+S[i+1:]

def maximize(g,P,Q,seed,w):
    A=g.A
    H=envelope(P,Q,A,w)
    best=seed
    def attempt(U,V):
        nonlocal best
        X=extend(g,U,w)
        if X is None:return False
        Y=extend(g,V,w)
        if Y is None:return False
        s=size(route(X,Y,A))
        if s>best[0]:best=s,X,Y
        return True
    def search(L,R,H,depth):
        w.charge('branch',1,200000)
        w['depth']=max(depth,w['depth'])
        w.charge('visit',len(H)+sum(map(len,H.values())))
        for block in sorted(scc(H),key=len,reverse=True):
            if len(block)<=best[0]:continue
            groups=defaultdict(list)
            for v in block:groups[v[0]].append(v)
            if len(groups)<=best[0]:continue
            # Try a completion of the entire proposed component
            if len(groups)==len(block):
                U,V=list(L),list(R)
                for i,a,b in block:U[i]=1<<a;V[i]=1<<b
                if attempt(U,V):
                    assert best[0]>=len(block)
                    continue
            h=set(block)
            deg=Counter()
            for v in block:
                for z in H[v]:
                    if z in h:
                        deg[v]+=1
                        deg[z]+=1
            pivot=max((i for i in groups if L[i].bit_count()>1 or R[i].bit_count()>1),key=lambda i:(sum(deg[v]for v in groups[i]),-len(groups[i]),-i))
            choices=sorted(groups[pivot],key=lambda v:-deg[v])
            for i,a,b in choices:
                if len(groups)<=best[0]:break
                U=g.close(pin(L,i,a),[i]);V=g.close(pin(R,i,b),[i])
                if U is None or V is None:continue
                if not attempt(U,V):continue
                allowed={v for v in block if U[v[0]]>>v[1]&1 and V[v[0]]>>v[2]&1}
                if len(allowed)>best[0]:
                    w.charge('filter',sum(len(H[v])+1 for v in allowed))
                    G={v:[z for z in H[v]if z in allowed]for v in sorted(allowed)}
                    # Fixing a value pair need not shrink the component.
                    if len(allowed)==len(block) and len(groups[i])==1:
                        # Subsequent calls must choose unfixed coordinates
                        assert (L,R)!=(U,V)
                    search(U,V,G,depth+1)
            if len(groups)-1>best[0]:
                G={v:[z for z in H[v]if z in h and z[0]!=pivot]for v in block if v[0]!=pivot}
                search(L,R,G,depth+1)
    search(P,Q,H,0)
    return best
