from search import *
def tables(t,plans,v):
    z=digit(79) if not v else 0
    # The 60 and 84 offsets are invariant when digit 79 changes.
    assert not t.d.supports[t.A[59]]&digit(79)
    toggles=sum(b for b,r in t.forms.items() if r&z)
    out=[(0,[(0,0)])]
    for p in sorted(plans):
        norm,steps=p
        relevant=union(x[2] for x in steps)
        s=relevant
        entries=[]
        assert relevant.bit_count()<=9
        while True:
            entries.append((s,shift(p,s^toggles if norm else s,z)))
            if not s:break
            s=(s-1)&relevant
        out.append((relevant,entries))
    return out

def solve(table,goal,w,mask0=0,x=0):
    w['states']+=1
    w['entries']+=sum(len(r) for m,r in table)
    if w['entries']+w['augment']>28000000:raise OverflowError
    allowed=[sorted({c for s,c in row}) for m,row in table]
    ub=matching(allowed,w)
    if ub<=goal:return ub,None
    weights=Counter()
    for (m,row),words in zip(table,allowed):
        if len(words)>1:
            for b in bits(m):weights[b]+=len(words)-1
    if not weights:return ub,(mask0,x)
    b=max(weights,key=lambda a:(weights[a],-a))
    for y in (0,b):
        reduced=[(m&~b,[(s,c) for s,c in row if not m&b or s&b==y]) for m,row in table]
        bound,wit=solve(reduced,goal,w,mask0|b,x|y)
        if bound>goal:return bound,wit
    return goal,None
if __name__=='__main__':
    t=Router('021')
    plans,sp=stage(t)
    w=Counter()
    for top,_,_,k,v in sorted(json.loads((base/'pack103/021.json').read_bytes()),reverse=True):
        if top<=13:break
        assert not sp[k]
        try:
            ans=solve(tables(t,plans[k],v),13,w)
        except OverflowError:
            print('overrun avoided',w)
            break
        print(k,v,ans,w,flush=True)
