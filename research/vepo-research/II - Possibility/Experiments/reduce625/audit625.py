from audit620v import *
from pathlib import Path
home=Path(__file__).parent
def audit():
    tiny()
    inv,K,active,laws,g=contract()
    w=Work()
    z=int(next(row.split()[-1] for row in (home/'arc.log').read_text().splitlines() if row.startswith('model mixed 24 ')),16)
    x={i:bool(z>>i&1) for i in inv.problem.a.source}
    mask=labels(K,x)
    for name,a in zip(('old','new','mixed','signed'),active+[mask],strict=True):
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
