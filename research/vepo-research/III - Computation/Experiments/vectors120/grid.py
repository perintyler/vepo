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

def gather(pins,bases,inc,ids,orders,ask,mode):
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
    if mode=='match':
        plan=schedule(rows)
        probe([(i,x) for i,x in plan if x is not None])
        for i,x in plan:
            if x is None:
                avail=rows[i]&~sum(memo) or rows[i]
                probe([(i,avail&-avail)])
    elif mode=='balanced':
        probe([(i,list(cols.values())[i%2]) for i,cols in enumerate(inc)])
    elif mode in ('two','local'):
        # For two paths. Pick maximum distinct first, stable tie.
        firstpath=max(inc[0],key=lambda p:len({row[p] for row in inc}))
        probe([(i,row[firstpath]) for i,row in enumerate(inc)])
        if mode=='local':
            other,=[p for p in inc[0] if p!=firstpath]
            probe([(i,row[other]) for i,row in enumerate(inc) if i not in dead])
    elif mode=='native':
        for path in inc[0]:probe([(i,g[path]) for i,g in enumerate(inc)])
    else:raise AssertionError()
    active=[i for i in range(len(rows)) if i not in dead]
    first=len(memo)
    probe([(next(i for i in active if rows[i]&x),x) for x in bits(union(rows[i] for i in active)&~sum(memo))])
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
    return dict(reports=reports,active=active,first=first,tape=tape,calls=len(tape),probes=sum(len(e['idx']) for e in tape),parses=sum(e['answer']['parses'] for e in tape))

