from collections import Counter
def missing(key):
    return f'direct view error: I/O error: missing Git object {key}: An object with id {key} could not be found'
def path(x,h):
    return '/'.join('ab'[int(c)] for c in format(x,f'0{h}b'))+'/leaf.go'
def gather(pins,bases,tree,layers,blob,dig,edits,cas,ask,group,mode):
    h=len(layers)
    stats=Counter()
    statuses={}
    payload={}
    tape=[]
    def observe(key,v):
        assert statuses.setdefault(key,v)==v
    def gates(x):
        return [tree]+[pair[(x>>(h-1-i))&1] for i,pair in enumerate(layers)]+[blob]
    def probe(i,x):
        name=path(x,h)
        a=ask([pins[i]],[name])
        stats.update(calls=1,positions=1,parses=a['parses'],tx=a['tx'],rx=a['rx'])
        tape.append(dict(row=i,x=x,reply=a))
        o,=a['report']['results']
        assert o['delta_id']==pins[i] and o['draft'] is None
        err=o.get('error')
        if mode=='opposite' or x==edits[i]:
            parts=path(edits[i],h).split('/')
            if err in [missing(bases[i]),missing(tree)]+['direct view error: I/O error: cannot read Git tree at "'+'/'.join(parts[:j])+'/"' for j in range(1,h+1)]:
                observe(bases[i],err)
                return
        if mode=='opposite':
            for k in gates(edits[i])[1:-1]:observe(k,None)
        for k in [bases[i]]+gates(x):
            if err==missing(k):
                observe(k,err)
                return
            observe(k,None)
        terminal=cas[i] if x==edits[i] else dig
        if err:
            assert terminal==cas[i] and err=='direct view error: lift error: CAS error: blob not found: '+terminal,err
            value=err
        else:
            f,=o['files']
            assert f['path']==name and f['language']=='Go' and f['digest']==terminal and not f['executable']
            value={k:v for k,v in f.items() if k!='path'}
        assert payload.setdefault(terminal,value)==value
    if mode=='opposite':
        def seek(i):
            stats['plan']+=1
            x=edits[i]
            for j,pair in enumerate(layers):
                bit=h-1-j
                if not statuses.get(pair[1-((x>>bit)&1)]):x^=1<<bit
            assert len(tape)<len(group)+h
            probe(i,x)
        for i in group:
            if blob in statuses:break
            seek(i)
        active=next((i for i in group if bases[i] in statuses and not statuses[bases[i]]),None)
        while active!=None and blob not in statuses:seek(active)
        for i in group:
            if bases[i] not in statuses or (not statuses[bases[i]] and not statuses.get(blob) and cas[i] not in payload):
                probe(i,edits[i])
        assert len(tape)<=len(group)+h
    else:
        for i in group:probe(i,edits[i])
    def live():
        return [i for i in group if not statuses.get(bases[i])]
    def choose(rows):
        stats['plan']+=1
        if statuses.get(tree):return
        choices=[]
        cut=False
        for pair in layers:
            v=[j for j,k in enumerate(pair) if not statuses.get(k)]
            if not v:cut=True;break
            choices.append(v)
        x=sum(v[0]<<(h-1-i) for i,v in enumerate(choices))
        if not cut and not statuses.get(blob) and dig not in payload:
            for i in rows:
                if edits[i]!=x:return i,x
            for j,v in enumerate(choices):
                if len(v)>1:return rows[0],x^(1<<(h-1-j))
        if not cut and blob not in statuses:return rows[0],x
        for j in reversed(range(len(choices))):
            for b in choices[j]:
                if layers[j][b] not in statuses:
                    return rows[0],x^((b^choices[j][0])<<(h-1-j))
        if tree not in statuses:return rows[0],x
    while mode!='opposite' and (rows:=live()):
        job=choose(rows)
        if job is None:break
        assert len(tape)<len(group)+h
        probe(*job)
    for i in group:
        if bases[i] not in statuses:
            assert len(tape)<len(group)+h
            probe(i,0)
    def project(i,order):
        files=[]
        for x in order:
            v=None
            for k in [bases[i]]+gates(x):
                if statuses[k]:
                    v=statuses[k]
                    break
            if not v:v=payload[cas[i] if x==edits[i] else dig]
            if type(v)==str:return dict(status='unavailable',delta_id=pins[i],draft=None,error=v)
            files.append(dict(v,path=path(x,h)))
        return dict(status='parse_error' if any(f['issue'] for f in files) else 'clean',delta_id=pins[i],draft=None,files=files)
    return project,dict(statuses=statuses,payload=payload,tape=tape,**stats)

