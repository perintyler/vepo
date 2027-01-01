import sys,json,itertools
from pathlib import Path
from collections import Counter
def audit(file):
    o=json.loads(Path(file).read_bytes())
    m=o['meta']
    A=range(3)
    stats=Counter()
    h=Counter()
    saved=[]
    for t,c in enumerate(o['trace']):
        missing=set(c['loss'])
        layer,=m['layers']
        live={i for i in A if {m['bases'][i],layer[i]}.isdisjoint(missing)}
        f=len(missing.intersection(layer))
        n=len(live)
        absent=m['blob'] in missing
        cert=3 if not n else 3-n+(max(n,3-n,f+1) if absent else n+max(3-n,f+int(f<2)))
        cols={}
        for i,x in itertools.product(A,A):
            v=c['observed'][x]['report']['results'][i]
            label=v['error'] if 'error' in v else v['files'][0]['digest']
            cols[i,x]={('row',i)}
            if i in live:cols[i,x]|={('gate',i),('gate',x),('payload',label)}
        need=set.union(*cols.values())
        def covers(Q):
            stats['trials']+=1
            assert stats['trials']<=200000
            return set().union(*(cols[p] for p in Q))==need
        optimum=next(k for k in range(3,10) if any(covers(q) for q in itertools.combinations(cols,k)))
        assert optimum==cert,(t,live,missing,optimum,cert)
        stats['lower']+=optimum
        seq={}
        for method in ('joint','seek'):
            z,=c['result'][method]['chunks']
            q=[(e['row'],e['x']) for e in z['tape']]
            assert covers(q) and len(q)>=optimum
            if method=='seek':assert len(q)<=optimum+1
            seq[method]=q
            h[method,'absent' if absent else 'present',len(q)-optimum]+=1
        diff=len(seq['joint'])-len(seq['seek'])
        stats['win' if diff>0 else 'loss' if diff<0 else 'tie']+=1
        stats['saving']+=diff
        saved.append([t,optimum,seq])
    print(stats,h)
    return saved
a,b=map(audit,sys.argv[1:])
print('changed',sum(x!=y for x,y in zip(a,b)))
print('first',next(((x,y) for x,y in zip(a,b) if x!=y),None))
print('waste',next(y for y in b if len(y[-1]['seek'])>y[1]))
