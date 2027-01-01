from collections import Counter
def missing(key):
    return f'direct view error: I/O error: missing Git object {key}: An object with id {key} could not be found'
def path(x,h):
    assert h==2
    return chr(97+x//3)+'/'+chr(97+x%3)+'/leaf.go'
def gather(pins,bases,tree,layers,blob,dig,edits,cas,ask,group,mode,bridge=None,allrows=False,mandatory=None):
    h=len(layers)
    stats=Counter()
    statuses={}
    payload={}
    tape=[]
    unresolved=set(k for pair in layers for k in pair)
    def observe(key,v):
        unresolved.discard(key)
        assert statuses.setdefault(key,v)==v
    def gates(x):
        return [tree]+[pair[divmod(x,3)[i]] for i,pair in enumerate(layers)]+[blob]
    def probe(i,x):
        name=path(x,h)
        a=None
        event=None
        if bridge and x in edits[i] and statuses.get(bases[i],True)==None and statuses.get(blob,True)==None:
            assert all(k in statuses and statuses[k]==None for k in gates(x))
            a,event=bridge(i,x,name)
        if a is None:
            a=ask([pins[i]],[name])
            stats.update(calls=1,positions=1,parses=a['parses'],tx=a['tx'],rx=a['rx'])
        else:stats['symbolic']+=1
        tape.append(dict(row=i,x=x,reply=a,bridge=event))
        o,=a['report']['results']
        assert o['delta_id']==pins[i] and o['draft'] is None
        err=o.get('error')
        dirs={'direct view error: I/O error: cannot read Git tree at "'+'/'.join(path(w,h).split('/')[:j])+'/"' for w in edits[i] for j in range(1,h+1)}
        if err in dirs or err in (missing(bases[i]),missing(tree)):
            observe(bases[i],err)
            return
        for w in edits[i]:
            for k in gates(w)[1:-1]:observe(k,None)
        for k in [bases[i]]+gates(x):
            if err==missing(k):
                observe(k,err)
                return
            observe(k,None)
        terminal=cas[i].get(str(x),dig)
        if err:
            assert terminal!=dig and err=='direct view error: lift error: CAS error: blob not found: '+terminal,err
            value=err
        else:
            f,=o['files']
            assert f['path']==name and f['language']=='Go' and not f['executable'] and f['digest']==terminal
            value={k:v for k,v in f.items() if k!='path'}
        assert payload.setdefault(terminal,value)==value
    dims=[len(a) for a in layers]
    budget=sum(len(edits[i]) for i in group)+sum(dims)+len(group)+1
    covered=[list(map(set,zip(*(divmod(x,3) for x in row)))) for row in edits]
    last=[[0]*w for w in dims]
    if mode in ('queue','chain'):
        for pos,i in enumerate(group,1):
            for j,row in enumerate(covered[i]):
                stats['index']+=len(row)
                for b in row:last[j][b]=pos
    if mode=='queue':
        queues=[]
        successors=[]
        for stamp in last:
            buckets=[[] for _ in range(len(group)+1)]
            for b,p in enumerate(stamp):buckets[p].append(b)
            queues.append([b for bucket in buckets for b in bucket])
            successors.append(list(range(1,len(stamp)+1))+[0])
            stats['sort']+=3*len(stamp)+1+len(buckets)
    def select(i,j):
        opts=layers[j]
        skip=covered[i][j]
        if mode=='queue':
            Q=queues[j]
            link=successors[j]
            prev=len(Q)
            while link[prev]<len(Q):
                p=link[prev]
                b=Q[p]
                if opts[b] in statuses:
                    link[prev]=link[p]
                    stats['retire']+=1
                    continue
                stats['visit']+=1
                if b not in skip:return b
                prev=p
            return 0
        stats['visit']+=len(opts)
        todo=[b for b,k in enumerate(opts) if k not in statuses and b not in skip]
        return min(todo,key=last[j].__getitem__,default=0)
    def seek(i):
        stats['plan']+=1
        a,b=(select(i,j) for j in range(h))
        assert len(tape)<budget
        if allrows and a==b==0 and bases[i] not in statuses and blob in statuses and not statuses[blob]:
            for y in tape:
                w=y['x']
                if w not in edits[i] and all(k in statuses and not statuses[k] for k in gates(w)):
                    probe(i,w)
                    return
        probe(i,3*a+b)
    if mode!='joint':
        for i in group:
            if not allrows and blob in statuses and not statuses[blob]:break
            if mandatory and mandatory[i] and not statuses.get(blob):probe(i,mandatory[i][0])
            else:seek(i)
        first=next((i for i in group if bases[i] in statuses and not statuses[bases[i]]),None)
        while first!=None and blob not in statuses:seek(first)
    for i in group:
        for w in edits[i]:
            if statuses.get(bases[i]) or (bases[i] in statuses and statuses.get(blob)):break
            if cas[i][str(w)] not in payload:probe(i,w)
    active=[i for i in group if not statuses[bases[i]]]
    if active:
        while unresolved:
            seek(active[0])
        if not statuses[blob] and dig not in payload:
            from itertools import product
            options=[[b for b,k in enumerate(pair) if not statuses[k]] for pair in layers]
            for i in active:
                for bits in product(*options):
                    stats['plan']+=1
                    x=3*bits[0]+bits[1]
                    if x not in edits[i]:
                        probe(i,x)
                        break
                if dig in payload:break
    def project(i,order):
        files=[]
        for x in order:
            v=None
            for k in [bases[i]]+gates(x):
                if statuses[k]:
                    v=statuses[k]
                    break
            if not v:v=payload[cas[i].get(str(x),dig)]
            if type(v)==str:return dict(status='unavailable',delta_id=pins[i],draft=None,error=v)
            files.append(dict(v,path=path(x,h)))
        return dict(status='parse_error' if any(f['issue'] for f in files) else 'clean',delta_id=pins[i],draft=None,files=files)
    return project,dict(statuses=statuses,payload=payload,tape=tape,**stats)

