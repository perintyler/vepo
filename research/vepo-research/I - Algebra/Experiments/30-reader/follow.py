from collections import Counter, deque
from git_replay import TIP, git
from run_git import minimum_subset, ordinary
from row_hint import encode, receive


def oracle(g, tips, weights):
    def reach(v):
        d = {v: 0}
        queue = deque([v])
        while queue:
            x = queue.popleft()
            for y in g[x]:
                if y not in d:
                    d[y] = 1 + d[x]
                    queue.append(y)
        return d
    a, b = tips
    p, q = reach(a), reach(b)
    heads = tuple(x for x, d in [(a,q),(b,p)] if x not in d)
    def win(m, n):
        return min(p.keys() & q.keys(), key=lambda v: (m*p[v]+n*q[v],v), default=None)
    return heads, win(1,1) if len(heads)==2 else None, win(*weights)


def propose(g,tips,stats):
    n=next(ordinary(g,tips))
    queue=list(tips)
    named=set(queue)
    rows={}
    for x in queue:
        rows[x]=g[x]
        if len(rows)==n:
            break
        for y in g[x]:
            if y not in named:
                named.add(y)
                queue.append(y)
    a=minimum_subset(rows,tips,tuple(rows),stats)
    b=minimum_subset(rows,tips,tuple(reversed(rows)),stats)
    best=min((a,b),key=len)
    return n,best,encode(tips,best)


def run():
    raw=[r.split() for r in git('rev-list','--parents','--topo-order',TIP).decode().splitlines()]
    ids={x:i for i,x in enumerate(sorted(r[0] for r in raw))}
    g={ids[x]:tuple(ids[y] for y in ps) for x,*ps in raw}
    assert len(g)==469
    stats=Counter()
    counts=Counter()
    totals={c:Counter() for c in ('normal','flip','swap','reorder','other','weighted','next')}
    pairs=[ps for ps in g.values() if len(ps)==2]
    from pathlib import Path
    saved=Path(__file__).with_name("wire.txt").read_text().splitlines()
    for j,tips in enumerate(pairs):
        def verify(label,wire,truth,query=tips,weights=(1,1),reverse=False):
            seen={}
            def read(x):
                assert x not in seen
                seen[x]=g[x][::-1] if reverse else g[x]
                return seen[x]
            got=receive(wire,query,weights,read,budget=n)
            assert len(seen)<=n and (got is None or got==truth)
            counts['reads']+=len(seen)
            counts['trials']+=1
            assert counts['reads']<6000000 and counts['trials']<20000
            totals[label].update(dict(cases=1,reads=len(seen),arcs=sum(map(len,seen.values())),
                                      accepted=got is not None,refused=got is None,
                                      refused_reads=len(seen) if got is None else 0))
            if label=='normal':
                assert got is not None and len(seen)==len(best)
        a,b,n,k,wire=saved[j].split()
        assert (int(a),int(b))==tips
        n=int(n)
        frame=bytes.fromhex(wire)
        best=range(int(k))
        counts.update(dict(prefix=n,bytes=len(frame),improved=len(best)<n))
        expected=oracle(g,tips,(1,1))
        verify('normal',frame,expected)
        for bit in range(len(frame)*8):
            mutated=bytearray(frame)
            mutated[bit//8]^=1<<(bit%8)
            verify('flip',bytes(mutated),expected)
        code=int.from_bytes(frame,'little')
        for bit in range(16,len(frame)*8-1):
            if (code>>bit)&3 in (1,2):
                verify('swap',(code^(3<<bit)).to_bytes(len(frame),'little'),expected)
        verify('reorder',frame,expected,reverse=True)
        other=tips[::-1]
        verify('other',frame,oracle(g,other,(1,1)),other)
        skew=(257,1)
        verify('weighted',frame,oracle(g,tips,skew),weights=skew)
        nxt=pairs[(j+1)%len(pairs)]
        verify('next',frame,oracle(g,nxt,(1,1)),nxt)
        print(*tips,n,len(best),frame.hex())
    assert counts['prefix']==3338 and counts['bytes']==439 and totals['normal']['reads']==1145
    assert totals['flip']['reads']==totals['flip']['accepted']==0
    print('produce',dict(stats),'summary',dict(counts))
    for label,c in totals.items():
        print(label,dict(c))


if __name__=='__main__':
    run()
