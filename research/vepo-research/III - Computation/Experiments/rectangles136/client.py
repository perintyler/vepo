from collections import Counter,defaultdict
def gather(pins,bases,tree,leaves,paths,orders,ask,mode,expected):
    n=len(pins)
    rows=list(range(n))
    cols=list(range(len(paths)))
    dead={}
    live=set()
    common={}
    seen={}
    cost=Counter()
    tape=[]
    def git(k):return f'direct view error: I/O error: missing Git object {k}: An object with id {k} could not be found'
    def private(k):return f'direct view error: lift error: CAS error: blob not found: {k}'
    def probe(ii,jj):
        assert ii and jj
        ans=ask([pins[i] for i in ii],[paths[j] for j in jj])
        cost.update(calls=1,probes=len(ii)*len(jj),parses=ans['parses'],tx=ans['tx'],rx=ans['rx'])
        tape.append(dict(rows=ii,cols=jj,answer=ans))
        for i,out in zip(ii,ans['report']['results'],strict=True):
            assert pins[i]==out['delta_id'] and out['draft'] is None
            if out['status']!='unavailable':
                live.add(i)
                cost['attempts']+=len(jj)
                for j,f in zip(jj,out['files'],strict=True):
                    assert f['path']==paths[j] and f['digest']==expected[i][j]
                    seen[i,j]=f
                continue
            err=out['error']
            if err==git(bases[i]):
                dead[i]=out
                cost['attempts']+=1
                continue
            live.add(i)
            if err==git(tree):
                common.update({j:err for j in cols})
                cost['attempts']+=1
                for j in jj:seen[i,j]=err
                continue
            j,=[j for j in jj if err in (git(leaves[j]),private(expected[i][j]))]
            if err==git(leaves[j]):common[j]=err
            else:cost['late']+=1
            seen[i,j]=err
            cost['attempts']+=1+jj.index(j)
    def finish(idx,share):
        while True:
            work=defaultdict(list)
            for i in idx:
                if i in dead:continue
                js=tuple(j for j in cols if (i,j) not in seen and (not share or j not in common))
                if not js and i not in live:js=(0,)
                if js:work[js].append(i)
            if not work:return
            for js,ii in work.items():probe(ii,list(js))
    if mode in ('full','skip','columns'):
        for j in cols:
            ii=[i for i in rows if mode=='full' or i not in dead]
            if not ii:break
            if mode=='columns' and j>0:
                if j not in common:probe(ii[:1],[j])
                if j not in common and len(ii)>1:probe(ii[1:],[j])
            else:probe(ii,[j])
    elif mode=='retry':
        finish(rows,False)
    elif mode in ('gate','leader'):
        if mode=='gate':probe(rows,[0])
        for i in rows:
            if i in dead:continue
            finish([i],True)
            if i in live:break
        finish(rows,True)
    else:raise ValueError(mode)
    assert len(live)+len(dead)==n
    def project(i,seq):
        if i in dead:return dead[i]
        rec=[]
        for p in seq:
            j=paths.index(p)
            v=seen[i,j] if (i,j) in seen else common[j]
            if isinstance(v,str):return dict(delta_id=pins[i],draft=None,status='unavailable',error=v)
            rec.append(v)
        status='parse_error' if any(o['issue'] is not None for o in rec) else 'clean'
        return dict(delta_id=pins[i],draft=None,status=status,files=rec)
    reports=[dict(tool='tree-sitter',results=[project(i,o) for i in rows]) for o in orders]
    return dict(reports=reports,tape=tape,late=cost.pop('late',0),**cost)

