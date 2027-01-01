from front621 import *
from price_pruning import simplify_prices,refuted
from collections import defaultdict

def add(F,terms,a):
    q=set(terms)-{TRUE}
    if -TRUE in q or any(-t in q for t in q) or not a:return
    neg=next((t for t in q if t<0),None)
    if neg is None:F[tuple(sorted(q))]+=a
    else:
        add(F,q-{neg},a)
        add(F,(q-{neg})|{-neg},-a)

def sub(t,M):
    return M.get(t,t) if t>0 else -M.get(-t,-t)

def normalize(C,F,M,w):
    rows=set()
    for c in C:
        w.charge('literals',len(c))
        row={sub(t,M) for t in c}-{-TRUE}
        if TRUE in row or any(-t in row for t in row):continue
        if not row:raise Infeasible()
        rows.add(tuple(sorted(row)))
    values=Counter()
    for r,a in F.items():add(values,[sub(t,M) for t in r],a)
    return sorted(rows),Counter({r:a for r,a in values.items() if a})

def step(V,C,F,w):
    units={}
    occurs=defaultdict(list)
    near=defaultdict(set)
    for c in C:
        if len(c)==1:
            t=c[0]
            j=abs(t)
            val=TRUE if t>0 else -TRUE
            if units.setdefault(j,val)!=val:raise Infeasible()
        w.charge('adjacency',len(c)**2)
        for t in c:
            occurs[t].append(c)
            near[abs(t)].update(map(abs,c))
    if units:
        w['fixed']+=len(units)
        return units
    loss=Counter()
    for r,a in F.items():
        if len(r)==2:
            for j in r:
                loss[j if a<0 else -j]+=abs(a)
                near[j].update(r)
    choices=[]
    for j in sorted(V):
        for s in (j,-j):
            gain=F[j,]*(1 if s>0 else -1)-loss[s]
            if gain<0:continue
            blocks=occurs[-s]
            if not blocks:t=TRUE
            elif len(blocks)==1 and len(blocks[0])==2:
                t=next(i for i in blocks[0] if i!=-s)
            else:continue
            choices.append((int(t!=TRUE),len(near[j]),j,s,t))
    excluded=set()
    M={}
    for _,_,j,s,t in sorted(choices):
        if j in excluded:continue
        M[j]=t if s>0 else -t
        excluded.update(near[j])
        excluded.add(j)
        w['pure' if t==TRUE else 'equal']+=1
    return M
def simplify(V,C,pairs,weights,w,linear=True,shrink=True):
    V=set(V)
    hard,terms=simplify_prices(C,pairs,w)
    F=Counter()
    more=refuted(hard,[tuple(-s for s in t) for t in terms],w) if linear else [False]*len(terms)
    for t,a,b in zip(terms,weights,more,strict=True):
        if b and len(t)==2:
            w['linear']+=1
            add(F,[t[0]],a)
            add(F,[t[1]],a)
            add(F,[],-a)
        else:add(F,t,a)
    rows,F=normalize(hard,F,{},w)
    w['pairs_before']=sum(len(t)==2 for t in F)
    history=[]
    while shrink:
        M=step(V,rows,F,w)
        if not M:break
        assert set(M)<=V and not set(map(abs,M.values()))&M.keys()
        history.append(M)
        rows,F=normalize(rows,F,M,w)
        V-=M.keys()
    w.update(passes=len(history),variables=len(V),rows=len(rows),terms=len(F),pairs_after=sum(len(t)==2 for t in F))
    return V,rows,F,history
def optimize(V,C,pairs,weights,w,solver=wb.optimize,linear=True,shrink=True):
    reduced,rows,F,history=simplify(V,C,pairs,weights,w,linear,shrink)
    terms=sorted(t for t in F if t)
    score,x=solver(reduced,rows,[t if len(t)==2 else (t[0],TRUE) for t in terms],[F[t] for t in terms],w)
    score+=F[()]
    x[TRUE]=True
    def val(t):return x[abs(t)]==(t>0)
    for M in reversed(history):x.update({j:val(t) for j,t in M.items()})
    assert all(any(map(val,c)) for c in C)
    assert score==sum(a for t,a in zip(pairs,weights) if all(map(val,t)))
    del x[TRUE]
    return score,x
if __name__=='__main__':
    import mixed_callers
    mixed_callers.optimize=optimize
    run([0])
