from lift import *

def load():
    g,rows,n=inputs(base/'moment88','021')
    _,nodes,pattern,a,ws,_,_=json.loads((base/'simul92/pred.json').read_bytes())
    size,H,E,F,_=json.loads((base/'relative91/021main.json').read_bytes())
    d=Back(n)
    d.node=nodes
    d.unique={tuple(v):i for i,v in enumerate(nodes) if i>=2}
    pattern=[{int(k):v for k,v in p.items()} for p in pattern]
    assert [sum(p) for p in pattern]==E
    return d,g,rows,pattern,H,E,F

def backward(d,g,m,t,seed):
    parents=[[] for _ in g]
    for u,edges in enumerate(g):
        for v,z in edges:parents[v].append((u,1 if not z else d.mk(abs(z),int(z<0),int(z>0))))
    col=[seed if x&t else 0 for x in m]
    total=col.copy()
    for i in range(5):
        nxt=[0]*len(g)
        for u,y in enumerate(col):
            if not y:continue
            for v,x in parents[u]:
                d.visits+=1
                if d.visits>8000000:raise OverflowError
                nxt[v]=d.op(nxt[v],d.op(y,x,False),True)
        col=nxt
        total=[d.op(a,b,True) for a,b in zip(total,nxt)]
    bound=0
    for y in col:bound=d.op(bound,y,True)
    col=[d.op(y,bound,True) for y in total]
    return col
def main(path):
    d,g,rows,pattern,H,E,F=load()
    bad=[i for i,e in enumerate(E) if e.bit_count()>F[i].bit_count()]
    t=1<<78
    assert all(not F[i]&t for i in bad)
    one=d.mk(79,0,1)
    raw={i:sum(j for j,p in pattern[i].items() if d.op(p,one,False)) for i in bad}
    labels=lambda v:tuple(b.bit_length() for b in bits(v))
    print('if forced',Counter(labels(e) for e in raw.values()),flush=True)
    seed=0
    for i in bad:
        for j,p in pattern[i].items():
            if not j&raw[i]:seed=d.op(seed,p,True)
    active=set(bad)
    q=list(bad)
    while q:
        u=q.pop()
        for v,x in g[u]:
            d.visits+=1
            if d.visits>8000000:raise OverflowError
            if v not in active:q.append(v);active.add(v)
    col=backward(d,[v if i in active else [] for i,v in enumerate(g)],[row[1] for row in rows],t,seed)
    print('reach',seed,len(set(col)),sum(bool(col[i]) for i in bad),d.stats(),flush=True)
    new=E.copy()
    for i in bad:
        new[i]=raw[i]|sum(j for j,p in pattern[i].items() if d.op(p,col[i],False))
    print('upper',Counter(labels(new[i]) for i in bad))
    bad2=[i for i in bad if new[i].bit_count()>F[i].bit_count()]
    print('failures',len(bad2))
    constraints=set((e,f) for e,f in zip(new,F) if e and e.bit_count()<=f.bit_count())
    w=Counter()
    forms=design(H,constraints,w)
    print('remainder design',forms is not None,w,d.stats())
    (path/'trimmed.json').write_text(json.dumps([new,forms]))
if __name__=='__main__':main(Path(sys.argv[1]))
