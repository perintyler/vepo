from collections import Counter
def missing(key):
    return f'direct view error: I/O error: missing Git object {key}: An object with id {key} could not be found'
def path(bits):return '/'.join(['ab'[b] for b in bits]+['leaf.go'])
def gather(pin,layers,base,tree,blob,dig,ask,mode):
    status={}
    stats=Counter()
    tape=[]
    record=None
    def note(k,e):
        assert status.setdefault(k,e)==e
    def unknown(bits):
        for k in [base,tree]+[a[b] for a,b in zip(layers,bits)]+[blob]:
            stats['consider']+=1
            if k not in status:return True
            if status[k]:return False
        return False
    def choose():
        if status.get(base) or status.get(tree):return
        bits=[]
        needed=False
        for pair in layers:
            stats['consider']+=1
            v=next((b for b,k in enumerate(pair) if k not in status),None)
            if v is not None:needed=True
            else:
                v=next((b for b,k in enumerate(pair) if not status[k]),None)
                if v is None:
                    if needed:return tuple(bits+[0]*(len(layers)-len(bits)))
                    return
            bits.append(v)
        if needed or blob not in status:return tuple(bits)
    def probe(bits):
        nonlocal record
        p=path(bits)
        ans=ask([pin],[p])
        stats.update(calls=1,positions=1,rx=ans['rx'],tx=ans['tx'],parses=ans['parses'])
        tape.append(dict(path=p,answer=ans))
        o,=ans['report']['results']
        assert o['delta_id']==pin and o['draft'] is None
        e=o.get('error')
        for k in [base,tree]+[a[b] for a,b in zip(layers,bits)]+[blob]:
            if e==missing(k):
                note(k,e)
                return
            note(k,None)
        assert not e,e
        f,=o['files']
        assert f['path']==p and f['digest']==dig and not f['executable'] and f['language']=='Go'
        v={k:x for k,x in f.items() if k!='path'}
        assert record is None or record==v
        record=v
    rounds=[]
    if type(mode)==int:
        from optimize import solve,stages,wave
        for r in range(mode,0,-1):
            if status.get(base) or status.get(tree):break
            batch=wave(layers,status,blob,r)
            if not batch:break
            rounds.append(batch)
            for bits in batch:probe(bits)
        assert stats['calls']<=solve(stages(layers),mode)[0]
    elif mode=='lex':
        from itertools import product
        for bits in product(range(2),repeat=len(layers)):
            if unknown(bits):probe(bits)
    else:
        while (bits:=choose()) is not None:
            assert stats['positions']<len(layers)+1
            probe(bits)
    def project(order):
        files=[]
        for bits in order:
            for k in [base,tree]+[a[b] for a,b in zip(layers,bits)]+[blob]:
                if status[k]:return dict(delta_id=pin,draft=None,status='unavailable',error=status[k])
            files.append(dict(record,path=path(bits)))
        return dict(delta_id=pin,draft=None,status='parse_error' if any(f['issue'] for f in files) else 'clean',files=files)
    return project,dict(rounds=rounds,tape=tape,status=status,record=record,**stats)

