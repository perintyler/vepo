from degree import analyze
from pathlib import Path
import sys,json
sys.path.extend([str(Path(__file__).resolve().parent.parent/name)
                 for name in ('rank02','pivot03','cut01')])
from test_rank import hidden,generated
from test_interval import real
from test_pivot import outcome


def oracle(y,n,v):
    a=[int(t==v) for t in y]
    b=a[:]
    for i in range(n):
        bit=1<<i
        for x in range(1<<n):
            if x&bit:
                a[x]-=a[x^bit]
                b[x^bit],b[x]=b[x^bit]+b[x],b[x^bit]-b[x]
    level=[0]*(n+1)
    for x,w in enumerate(b):
        level[x.bit_count()]+=w*w
    return max((x.bit_count() for x,c in enumerate(a) if c),default=-1),level


def run(name,n,blocks,r):
    result,work=analyze(blocks,n,r)
    degrees={v:q['degree'] for v,q in result.items()}
    edges=sum(q['faces'][1] for q in result.values())//2 if n else 0
    active=None
    if n<=12:
        y=[outcome(blocks,r,x) for x in range(1<<n)]
        for v,q in result.items():
            assert (q['degree'],q['walsh'])==oracle(y,n,v)
        counts=[sum(not (x>>i&1) and y[x]!=y[x|1<<i] for x in range(1<<n))
                for i in range(n)]
        active=sum(k>0 for k in counts)
        assert edges==sum(counts)
    if name=='hidden':
        assert degrees['P']==max(1,n-1)
    if name in ('and','parity'):
        assert degrees['P']==n
    print(json.dumps(dict(name=name,n=n,r=r,work=work,degrees=degrees,
                          active=active,edges=edges,certificate=result)),flush=True)


def all_cases():
    for name,blocks,r,scores,_ in generated():
        run(name,len(scores),blocks,r)
    for n in (1,2,3,4,8,12):
        run('hidden',n,hidden(n),n+1)
    for r in (8,231,408,430,482,999):
        def label(data):
            return ''.join('P' if (b'fn lookup' in w if r==231 else w==b'}\n') else 'F'
                           for w in data.splitlines(True))
        run('source',12,[(i,label(a),label(b)) for i,(a,b) in enumerate(real())],r)
    run('empty',0,[],1)
    run('unused',8,[(1,'P','F')],1)
    for n in (6,96):
        run('and',n,[(i,'','P') for i in range(n)]+[(0,'P','P')],n+1)
    for n in (8,20):
        s=''.join('P' if (n-j)%2 else 'F' for j in range(n+1))
        run('parity',n,[(i,'','F') for i in range(n)]+[(0,s,s)],n+1)


if __name__=='__main__':
    assert __debug__
    all_cases()
