from spelling_program import Graph,flatten

def prefix(seq):
    cut=max((i+1 for i in range(len(seq)-1) if seq[i]>seq[i+1]),default=0)
    return bytes(j+1 for j in seq[:cut])+b'\0'

def restore(q,free):
    assert q[-1]==0
    p=bytes(x-1 for x in q[:-1])
    assert set(p)<=free and len(set(p))==len(p)
    return p+bytes(sorted(free-set(p)))

def compact(g,a,L):
    work=type(L)()
    h=Graph(work)
    ids=[0,1]
    for v,seq in g.nodes[2:]:
        if isinstance(v,bytes):
            L.charge('order',len(seq))
            q=prefix(seq)
            assert restore(q,set(seq))==seq and len(v)<=128
            node=(v,q)
        else:
            node=v,tuple((b,ids[u]) for b,u in seq)
        ids.append(h.intern(node))
    for k,v in work.items():L.charge('new_'+k,v)
    a["program"]=[ids[x] for x in a["program"]]
    flatten(h,a)
