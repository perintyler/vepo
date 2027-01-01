def fit(train,pins,bases,tree_id,leaves,cas,paths):
    errors={}
    special={}
    healthy={}
    def bind(key,out):
        assert out['status']=='unavailable' and key in out['error']
        prior=errors.setdefault(key,out['error'])
        assert prior==out['error']
    for p in paths:
        for i,pin in enumerate(pins):
            v=[e['results'][p]['report']['results'][i] for e in train]
            for k,out in zip([bases[i],tree_id,leaves[p]],v[:3],strict=True):
                bind(k,out)
            assert len(v[4]['files'])==1
            healthy[i,p]=v[4]['files'][0]
            if v[3]!=v[4]:
                k,=[k for k in cas if k in v[3]['error']]
                bind(k,v[3])
                assert p not in special
                special[p]=(i,k)
    assert len({i for i,k in special.values()})==len(special)
    assert len(set(errors.values()))==len(errors)
    print('sensitive',special)
    return errors,special,healthy

def predict(model,pins,bases,tree_id,leaves,paths,orders,ask):
    errors,special,healthy=model
    by_error={v:k for k,v in errors.items()}
    live=set()
    unknown=set(range(len(pins)))
    status={}
    tape=[]
    def probe(p,idx):
        response=ask([pins[i] for i in idx],[p])
        tape.append(dict(path=p,idx=idx,answer=response))
        for i,out in zip(idx,response['report']['results'],strict=True):
            failure=by_error[out['error']] if out['status']=='unavailable' else None
            chain=[bases[i],tree_id,leaves[p]]
            if p in special and i==special[p][0]:chain.append(special[p][1])
            assert failure is None or failure in chain
            for k in chain:
                ok=failure!=k
                previous=status.setdefault(k,ok)
                assert previous==ok
                if not ok:break
            unknown.discard(i)
            if status[bases[i]]:live.add(i)
    todo=list(paths)
    # Use each sensitive donor first, saving missing leaves for other fresh rows.
    for p,(i,k) in special.items():
        if status.get(tree_id)==False:break
        probe(p,[i])
        if i in live:todo.remove(p)
    while todo and unknown and status.get(tree_id)!=False:
        p=todo[0]
        idx=sorted(unknown) if len(todo)==1 else [min(unknown)]
        probe(p,idx)
        if leaves[p] in status:todo.pop(0)
    if unknown:probe(paths[0],sorted(unknown))
    if live and status[tree_id]:
        for p in todo:probe(p,[min(live)])
    def project(i,order):
        payload=[]
        for p in order:
            causes=[bases[i],tree_id,leaves[p]]
            if p in special and i==special[p][0]:causes.append(special[p][1])
            for k in causes:
                if not status[k]:
                    return dict(status='unavailable',delta_id=pins[i],draft=None,error=errors[k])
            payload.append(healthy[i,p])
        result='parse_error' if any(r['issue'] is not None for r in payload) else 'clean'
        return dict(status=result,delta_id=pins[i],draft=None,files=payload)
    reports=[dict(tool='tree-sitter',results=[project(i,o) for i in range(len(pins))]) for o in orders]
    return dict(reports=reports,calls=len(tape),probes=sum(len(z['idx']) for z in tape),parses=sum(z['answer']['parses'] for z in tape),tape=tape)

