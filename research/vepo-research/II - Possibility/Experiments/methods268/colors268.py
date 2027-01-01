from syntax267 import *
def insert(row,m,w):
    w.charge('subsumption',len(row)+1)
    if any(not x&~m for x in row):return
    w.charge('entries',1,250000)
    row.difference_update([x for x in row if not m&~x])
    row.add(m)

def cycles(n,arcs,w):
    dist=[[set()for _ in range(n)]for _ in range(n)]
    for (i,j),values in arcs.items():
        for m in values:insert(dist[i][j],m,w)
    for k in range(n):
        for i in range(n):
            if i==k or not dist[i][k]:continue
            for j in range(n):
                if j==k or not dist[k][j]:continue
                for a,b in product(dist[i][k],dist[k][j]):
                    insert(dist[i][j],a|b,w)
    ans=set()
    for i in range(n):
        for m in dist[i][i]:insert(ans,m,w)
    return sorted(ans)

def measure268(raw,flag,w):
    D,decls,uses=raw
    x=tuple(0 for _ in D)
    y=tuple(v.index(v[-1])for v in D)
    F=(1<<len(D[0]))-1
    full={k:m for k,m in uses.items()if flag.get(k)}
    S,A,u,t=derive((D,decls,full),F,F,w)
    base={k:m for k,m in t.items()if flag[k]!={2}}
    extra=defaultdict(dict)
    for k,m in t.items():
        if k not in base:extra[k[0]][k]=m
    names=sorted(extra)
    def get(G):
        return {(i,j)for i,row in enumerate(G)for j,T in row.items()if not T[x[i]]>>y[j]&1}
    def table(mask):
        kept=dict(base)
        for j in indices(mask):kept.update(extra[names[j]])
        return derive((D,decls,kept),F,F,w)[1]
    arcs=defaultdict(set)
    fixed=get(table(0))
    for edge in fixed:arcs[edge].add(0)
    for j,name in enumerate(names):
        for edge in get(table(1<<j))-fixed:arcs[edge].add(1<<j)
    assert set(arcs)==get(A)
    Z=cycles(len(D),arcs,w)
    print('colors',len(names),len(arcs),len(fixed),size(route(x,y,A)),len(Z))
    active=set()
    for mask in Z:
        G=table(mask)
        so=route(x,y,G)
        assert size(so)>1
        parts=list(partition(S,G,w))
        assert len(parts)<=128
        region=next(Q for Q in parts if inside(x,Q))
        if not inside(y,region):answer='separated'
        else:
            core,_=fold(region,G,w)
            answer='connected'if all(m.bit_count()==1 for m in core)else 'unknown'
        print('cycle',[names[j].decode()for j in indices(mask)],answer,[p for p in so if len(p)>1])
        for edge,colors in arcs.items():
            i,j=edge
            if any(i in p and j in p for p in so):
                for a in colors:
                    if a and a&mask:active.add((names[a.bit_length()-1],i,j))
    for name,i,j in sorted(active):
        samples=[]
        for k,m in extra[name].items():
            _,p,line=k
            bad={p:m}
            for (z,r),row in u[name].items():
                if row&m:bad[z]=bad.get(z,F)&~row
            if set(bad)=={i,j} and bad[i]>>x[i]&1 and bad[j]>>y[j]&1:
                samples.append((p,line.strip().decode(errors='replace')[:150]))
        print('evidence',name.decode(),i,j,len(samples),samples[:2],[(p,r.strip().decode(errors='replace')[:120])for p,r in u[name]][:3])
    return w
if __name__=='__main__':
    root=Path(__file__).parent.parent
    hist=(root/'midpoint174'/'history.txt').read_text().splitlines()
    data={};groups=[]
    for runname,folder in zip(['transfer139','midpoint174','history118'],sys.argv[1:],strict=True):
        ix=json.loads((root/runname/'sources.json').read_bytes())
        groups.append(set(ix))
        for ref in ix:data[ref]=fetch(ix,folder,ref)
    demo=b'fn test() { a(); x::a(); y.a(); /* a(); */ }'
    buffers=list(dict.fromkeys([demo]+[v for r in sorted(data)for v in data[r].values()if v]))
    tables=parse(buffers)
    assert list(tables[demo].values())==[0,1,2]
    for label,G in zip('ABCD',[*groups[:2],groups[0]|groups[1],groups[2]]):
        refs=sorted(G,key=hist.index,reverse=True)
        w=Work()
        raw=scan_once([data[r]for r in refs],w)
        flag=annotate(raw,tables,w)
        print(label,len(G),w,flush=True)
        print("work",measure268(raw,flag,w),flush=True)
