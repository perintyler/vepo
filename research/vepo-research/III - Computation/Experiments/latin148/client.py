from collections import Counter,defaultdict
def gather(pins,bases,tree,leaves,paths,colors,orders,ask,mode):
    idx=list(range(len(pins)))
    n=len(idx)
    tape=[]
    rows={}
    cols={}
    data={}
    stats=Counter()
    def missing(key):
        return f'direct view error: I/O error: missing Git object {key}: An object with id {key} could not be found'
    def mark(table,key,v):
        assert table.setdefault(key,v)==v
    def color(i,j):
        stats['index']+=1
        return (i+j)%n
    def probe(j,ii):
        assert ii
        ans=ask([pins[i] for i in ii],[paths[j]])
        tape.append(dict(path=j,rows=ii,answer=ans))
        stats.update(calls=1,positions=len(ii),parses=ans['parses'],tx=ans['tx'],rx=ans['rx'])
        for i,o in zip(ii,ans['report']['results'],strict=True):
            assert o['delta_id']==pins[i] and o['draft'] is None
            e=o.get('error')
            if e==missing(bases[i]):
                mark(rows,i,e)
                continue
            mark(rows,i,None)
            if e in (missing(leaves[j]),missing(tree)):
                mark(cols,j,e)
                continue
            mark(cols,j,None)
            c=color(i,j)
            if e:
                assert e=='direct view error: lift error: CAS error: blob not found: '+colors[c],e
                mark(data,c,e)
            else:
                f,=o['files']
                assert f['path']==paths[j] and f['language']=='Go' and not f['executable'] and f['digest']==colors[c]
                mark(data,c,{k:v for k,v in f.items() if k!='path'})
    def perm(i):
        if i<n//2:return i
        if i==n-1:return n//2
        return i+1
    if mode=='native':
        for j in idx:probe(j,idx)
    elif mode in ('pivot','skip'):
        probe(0,idx)
    elif mode in ('diagonal','cover','eager'):
        for i in idx:
            j=i if mode=='diagonal' else perm(i)
            extra=[n-1] if i==0 and mode=='eager' else []
            probe(j,[i]+extra)
    elif mode=='adaptive':
        for i in idx:
            j=min((j for j in idx if j not in cols),key=lambda j:(color(i,j) in data,j!=perm(i),j))
            probe(j,[i])
    assert len(rows)==n
    active=[i for i in idx if rows[i]==None]
    if active:
        for j in idx:
            if j not in cols:
                if mode=='skip':probe(j,active)
                else:probe(j,[min(active,key=lambda i:color(i,j) in data)])
        # Fill only colors occurring on live cells, vectorizing repairs by column.
        pending=defaultdict(list)
        covered=set(data)
        if len(covered)<n:
            for j in idx:
                if cols[j]:continue
                for i in active:
                    c=color(i,j)
                    if c not in covered:
                        pending[j].append(i)
                        covered.add(c)
                if len(covered)==n:break
        for j,ii in pending.items():probe(j,ii)
    def project(i,order):
        files=[]
        for p in order:
            j=paths.index(p)
            v=rows[i] or cols[j] or data[(i+j)%n]
            if isinstance(v,str):return dict(delta_id=pins[i],draft=None,status='unavailable',error=v)
            files.append(dict(v,path=p))
        return dict(delta_id=pins[i],draft=None,status='parse_error' if any(f['issue'] for f in files) else 'clean',files=files)
    reports=[dict(tool='tree-sitter',results=[project(i,o) for i in idx]) for o in orders]
    return dict(reports=reports,tape=tape,classes=len(data),**stats)

