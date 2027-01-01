from bound import *
from closure import Work,_cut,ranked

def reach(adj,n,gap,reverse,work):
    stack=[n+int(reverse)]
    seen=set(stack)
    while stack:
        u=stack.pop()
        for v,c,j in adj[u]:
            work.visit()
            if reverse: c=adj[v][j][1]
            if c>=gap and v not in seen:
                seen.add(v)
                stack.append(v)
    return sum(1<<v for v in seen if v<n)

def residual(q,z,costs,piv,pinned,k,budget):
    n=len(z)
    h=sum(bool(bit and not bit&pinned) for bit,_ in q)
    r=sum(len(w) for bit,ws in q for i,w in enumerate(ws) if not bit&pinned or bool(k&bit)==i)
    budget.step(r,n,h,len(set(z))+16)
    m=matches(z)
    full=(1<<n)-1
    row=(0,0,0)
    for bit,ws in q:
        prices=costs.get(bit,(0,0))
        arms=[shifted(advance(row,w,m,full),prices[i]) for i,w in enumerate(ws) if not bit&pinned or i==bool(bit&k)]
        row=join(*arms,n)[0] if len(arms)==2 else arms[0]
    ans=end(row,n)-piv
    assert ans>=0
    return ans

def solve(n,rules,paths,targets,work,budget,verbose=False):
    def log(*args):
        if verbose: print(*args,flush=True)
    used=sum({1<<(abs(i)-1) for c in rules for i in c})
    costs={}
    mins={p:sweep(q,targets[p],used,costs,budget) for p,q in paths.items()}
    base=sum(mins.values())+sum(x for x,y in costs.values())
    gains=[0]*n
    for bit,(x,y) in costs.items():
        gains[bit.bit_length()-1]=x-y
    value,cut,adj,pending=_cut(gains,[tuple(sorted(c)) for c in rules],0,0,work)
    G=base-value
    if any(not any(bool(cut&(1<<(abs(i)-1)))==(i>0) for i in c) for c in pending):
        (v,k),=ranked(gains,rules,work=work)
        L=base-v
    else:
        L,k=G,cut
    U=0
    excess={}
    for p,q in paths.items():
        d,bits=recover(q,targets[p],used,k,budget)
        k|=bits
        U+=d
        diff=d-mins[p]-sum(costs[b][bool(b&k)] for b,_ in q if b in costs)
        assert diff>=0
        if diff: excess[p]=diff
    assert sum(excess.values())==U-L
    log('dual',G,L,U,excess)
    if U==L: return (G,L,U,U,U,k)
    def fixed(gap):
        on=reach(adj,n,gap,False,work)
        off=reach(adj,n,gap,True,work)
        return on,off
    on,off=fixed(U-G)
    assert not on&off and not on&~k and not off&k
    strict=sum(v.bit_count() for v in fixed(1))
    log('fixed',on.bit_count(),off.bit_count(),'all implication minima',strict)
    def bound(pins):
        M=0
        for p in excess:
            q=paths[p]
            active=sum(b for b,w in q)&used
            x=residual(q,targets[p],costs,mins[p],pins,k,budget)
            log('local',p,excess[p],x,'pinned',(active&pins).bit_count(),'of',active.bit_count())
            M+=x
        return min(U,L+M)
    pins=on|off
    first=bound(pins)
    last=first
    if first<U:
        for p in excess:
            for b,_ in paths[p]:
                if not b&used or b&pins: continue
                sol=ranked(gains,rules,on=b&~k,off=b&k,work=work)
                if not sol or base-sol[0][0]>=U: pins|=b
        last=bound(pins)
    return G,L,first,last,U,k
