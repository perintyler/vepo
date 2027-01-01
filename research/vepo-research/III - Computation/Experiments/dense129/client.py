def gather(pins,bases,tree,leaves,paths,orders,ask,mode,exists=None):
    idx=list(range(len(pins)))
    tape=[]
    dead={}
    data={}
    common={}
    def missing(key):
        return f'direct view error: I/O error: missing Git object {key}: An object with id {key} could not be found'
    def probe(j,rows):
        assert rows
        ans=ask([pins[i] for i in rows],[paths[j]])
        tape.append(dict(path=j,rows=rows,answer=ans))
        for i,o in zip(rows,ans['report']['results'],strict=True):
            assert o['delta_id']==pins[i] and o['draft'] is None
            if o['status']=='unavailable':
                e=o['error']
                if e==missing(bases[i]):
                    dead[i]=o
                    continue
                if e in (missing(leaves[j]),missing(tree)):
                    old=common.setdefault(j,e)
                    assert old==e
                data[i,j]=e
            else:
                rec,=o['files']
                data[i,j]=rec
    order=list(range(len(paths)))
    stats=0
    if mode=='stat':
        hint=[exists(k) for k in leaves]
        stats=len(hint)
        order.sort(key=lambda j:not hint[j])
    spare=mode if isinstance(mode,int) else 0
    probe(order[0],idx)
    active=[i for i in idx if i not in dead]
    for j in order[1:]:
        if mode=='native':probe(j,idx)
        elif active:
            if len(active)>1 and (spare or (mode=='stat' and not hint[j])):
                probe(j,active[:1])
                if j not in common:
                    probe(j,active[1:])
                    if spare:spare-=1
            else:probe(j,active)
    def project(i,seq):
        if i in dead:return dead[i]
        records=[]
        for p in seq:
            j=paths.index(p)
            v=data[i,j] if (i,j) in data else common[j]
            if isinstance(v,str):return dict(delta_id=pins[i],status='unavailable',draft=None,error=v)
            records.append(v)
        status='parse_error' if any(z['issue'] is not None for z in records) else 'clean'
        return dict(delta_id=pins[i],status=status,draft=None,files=records)
    reports=[dict(tool='tree-sitter',results=[project(i,o) for i in idx]) for o in orders]
    return dict(reports=reports,tape=tape,calls=len(tape),probes=sum(len(z['rows']) for z in tape),parses=sum(z['answer']['parses'] for z in tape),stats=stats)

