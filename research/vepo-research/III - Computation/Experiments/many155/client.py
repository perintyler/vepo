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
    def seek(i):
        stats['plan']+=1
        x=0
        for j,pair in enumerate(layers):
            bit=h-1-j
            covered={(w>>bit)&1 for w in edits[i]}
            v=next((b for b,k in enumerate(pair) if b not in covered and not statuses.get(k)),min(covered))
            x|=v<<bit
        assert len(tape)<sum(len(edits[i]) for i in group)+h+len(group)+1
        probe(i,x)
    if mode=='opposite':
        for i in group:
            if blob in statuses:break
            seek(i)
        first=next((i for i in group if bases[i] in statuses and not statuses[bases[i]]),None)
        while first!=None and blob not in statuses:seek(first)
    for i in group:
        for w in edits[i]:
            if statuses.get(bases[i]) or (bases[i] in statuses and statuses.get(blob)):break
            if cas[i][str(w)] not in payload:probe(i,w)
    active=[i for i in group if not statuses[bases[i]]]
    if active:
        while any(k not in statuses for pair in layers for k in pair):
            assert mode!='opposite'
            seek(active[0])
        if not statuses[blob] and dig not in payload:
            from itertools import product
            options=[[b for b,k in enumerate(pair) if not statuses[k]] for pair in layers]
            for i in active:
                for bits in product(*options):
                    stats['plan']+=1
                    x=sum(b<<(h-j-1) for j,b in enumerate(bits))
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

