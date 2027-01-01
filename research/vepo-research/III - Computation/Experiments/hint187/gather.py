from functools import cache
from itertools import combinations_with_replacement,product
from collections import Counter
def bits(m):
    while m:
        yield m&-m
        m&=m-1
def union(rows):
    z=0
    for m in rows:z|=m
    return z
def matching(rows):
    right={}
    def go(i,seen):
        for x in bits(rows[i]):
            if x in seen:continue
            seen.add(x)
            if x not in right or go(right[x],seen):
                right[x]=i
                return True
        return False
    for i in range(len(rows)):go(i,set())
    return {i:x for x,i in right.items()}
def schedule(rows):
    mat=matching(rows)
    return list(mat.items())+[(i,None) for i in range(len(rows)) if i not in mat]

def gather(pins,bases,inc,ids,orders,ask,mode,w):
    memo={}
    dead={}
    tape=[]
    rows=tuple(sum(cols.values()) for cols in inc)
    def probe(pairs):
        for path in inc[0]:
            idx=[i for i,x in pairs if inc[i][path]==x]
            if not idx:continue
            assert len(set(idx))==len(idx)
            answer=ask([pins[i] for i in idx],[path])
            tape.append(dict(path=path,idx=idx,answer=answer))
            for i,out in zip(idx,answer['report']['results'],strict=True):
                c=inc[i][path]
                assert out['draft'] is None and out['delta_id']==pins[i]
                if out['status']=='unavailable':
                    err=out['error']
                    if bases[i] in err:
                        dead[i]=out
                        continue
                    assert ids[c] in err
                    data=('error',err)
                else:
                    rec,=out['files']
                    assert rec['path']==path and rec['digest']==ids[c] and rec['executable']==False
                    data=('file',rec)
                if c in memo:assert memo[c]==data
                memo[c]=data

    log=Counter()
    def send(j,q):
        path=list(inc[0])[j]
        probe([(i,inc[i][path]) for i in q])
        return [i for i in q if i not in dead]
    def pack(Q):
        if not Q:return []
        paths=list(inc[0])
        answer=ask([pins[i] for i in Q],paths)
        tape.append(dict(path=paths,idx=Q,answer=answer))
        for i,out in zip(Q,answer['report']['results'],strict=True):
            assert out['draft'] is None and out['delta_id']==pins[i]
            if out['status']=='unavailable':
                err=out['error']
                if bases[i] in err:
                    dead[i]=out
                    continue
                c,=[x for x in inc[i].values() if ids[x] in err]
                data=('error',err)
                if c in memo:assert memo[c]==data
                memo[c]=data
            else:
                for path,rec in zip(paths,out['files'],strict=True):
                    c=inc[i][path]
                    assert rec['path']==path and rec['digest']==ids[c] and not rec['executable']
                    data=('file',rec)
                    if c in memo:assert memo[c]==data
                    memo[c]=data
        return [i for i in Q if i not in dead]
    if mode!='native':
        if mode=='both':pack(list(range(len(rows))))
        else:
            first=[2*g for g,x in enumerate(w) if x==0]
            rest=[2*g+(x-1) for g,x in enumerate(w) if x!=0]
            good=pack(first)
            send(0,[i^1 for i in good]+rest)
            send(1,[i^1 for i in rest if i not in dead])
            pack([i^1 for i in first+rest if i in dead])
        live=[i for i in range(len(rows)) if i not in dead]
        missing=union(rows[i] for i in live)&~sum(memo)
        log['recovered']+=missing.bit_count()
        probe([(next(i for i in live if x&rows[i]),x) for x in bits(missing)])
    elif mode=='native':
        for j in range(2):send(j,list(range(len(rows))))
    else:raise AssertionError(mode)
    active=[i for i in range(len(rows)) if i not in dead]
    first=len(memo)
    assert set(i for r in tape for i in r['idx'])==set(range(len(rows)))
    assert not union(rows[i] for i in active)&~sum(memo)
    def project(i,order):
        if i in dead:return dead[i]
        data=[]
        for p in order:
            kind,record=memo[inc[i][p]]
            if kind=='error':
                return dict(delta_id=pins[i],draft=None,status='unavailable',error=record)
            data.append(record)
        status='parse_error' if any(r['issue'] is not None for r in data) else 'clean'
        return dict(status=status,delta_id=pins[i],draft=None,files=data)
    reports=[dict(tool='tree-sitter',results=[project(i,o) for i in range(len(rows))]) for o in orders]
    return dict(log=log,wire=sum(e['answer']['wire'] for e in tape),reports=reports,active=active,first=first,tape=tape,calls=len(tape),probes=sum(len(e['idx'])*(2 if isinstance(e['path'],list) else 1) for e in tape),parses=sum(e['answer']['parses'] for e in tape))


