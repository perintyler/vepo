from ground620 import *
from data617 import compare as position
from itertools import product

def viable(graphdata,active,w):
    seeds,links,wants=graphdata
    catalog=defaultdict(set)
    paths=defaultdict(list)
    for j,p,name,key in seeds:
        if active[j]:catalog[p,name].add(key)
    for j,p,name,q,sym in links:
        if active[j]:paths[p,name].append((q,sym))
    def valid(p,sym,key):
        stack=[(p,sym)]
        seen=set()
        while stack:
            slot=stack.pop()
            if slot in seen:continue
            w.charge('back',1)
            seen.add(slot)
            if any(matches(k,key) for k in catalog[slot]):return True
            stack.extend(paths[slot])
            stack.extend((q,slot[1]) for q,_ in paths[slot[0],'*'])
        return False
    return {r for r in wants if valid(*r[1:])}

def tiny():
    w=Work()
    G=([(0,'m','f',('F',0)),(1,'n','f',('F',1))],
       [(0,'m','f','n','f'),(2,'n','f','m','f'),(3,'p','g','m','f'),(4,'q','*','p','*'),(5,'m','f','q','g')],
       [(6,p,n,('F',i)) for p,n in [('m','f'),('n','f'),('p','g'),('q','g')] for i in [0,1]])
    data=provenance(*G[:2],w)
    laws,_=select(data,G[2],[[1]*7],w)
    K=[['',0,TRUE,j+1] for j in range(7)]
    C=clauses(K,laws,w)
    assert len(laws)==8
    assert data['m','f'][('F',1)]=={frozenset([0,1])}
    for x in product((False,True),repeat=7):
        truth=viable(G,x,w)
        if not any(x[:2]):assert not truth
        assert truth=={r for r,S in laws.items() if any(all(x[i] for i in t) for t in S)}
        assert all(not x[r[0]] or r in truth for r in laws)==all(any(x[abs(t)-1]==(t>0) for t in row) for row in C)
    print('tiny',len(laws),len(C),dict(w))

def audit():
    tiny()
    inv,K,active,laws,g=contract()
    w=Work()
    z=int(next(row.split()[-1] for row in (home/'opt.log').read_text().splitlines() if row.startswith('model allnew ')),16)
    x={i:bool(z>>i&1) for i in inv.problem.a.source}
    mask=labels(K,x)
    for name,a in zip(('old','new','mixed','allnew'),active+[mask],strict=True):
        real=viable(g,a,w)
        assert real & laws.keys()=={r for r,S in laws.items() if any(all(a[i] for i in t) for t in S)}
        absent=[r for r in laws if a[r[0]] and r not in real]
        assert bool(absent)==(name=='mixed')
        print('reach',name,len(real),len(absent),dict(w))
    chunks,parts,_,_,_,files=corpus()
    assert K==chunks
    group=defaultdict(list)
    for i,b in enumerate(mask):
        if b:group[K[i][0]].append(i)
    buffers=[b''.join(parts[j] for j in js) for js in group.values()]
    B=Path(os.environ['BUILD'])
    _,_,_,imports,fields,calls=inputs()
    packets=[]
    for suffix,expected in [('.',imports),('field',fields),('call',calls)]:
        parsed,err=syn(B/suffix,buffers)
        assert not err
        packets.append(parsed)
        if suffix=='call':
            for js,records in zip(group.values(),parsed,strict=True):
                assert Counter((t,n,path) for t,l,h,n,path in records)==Counter((t,n,tuple(path)) for j in js for t,path,n in calls[j])
        else:position(parts,[group],[[(t,l,h,n,tuple(path)) for t,l,h,n,path in row] for row in expected]+parsed)
    a,b,c=packets
    d=[[(t,path,n) for t,l,h,n,path in row] for row in c]
    full=graph([[p] for p in group],a,b,d,files)
    actual=viable(full,[True]*len(group),w)
    wanted={(K[j][0],p,s,key) for j,p,s,key in laws if mask[j]}
    assert wanted<={(list(group)[j],p,s,key) for j,p,s,key in actual}
    print('selected',len(group),sum(map(len,buffers)),len(wanted),len(actual),dict(w),fingerprint(dict(zip(group,buffers))))
if __name__=='__main__':audit()
