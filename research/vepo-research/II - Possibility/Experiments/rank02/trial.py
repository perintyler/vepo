import sys,json
from pathlib import Path
from test_rank import check, generated, hidden
from rank import search
sys.path.append(str(Path(__file__).resolve().parent.parent/'cut01'))
from test_interval import real,mtbdd


def min_width(n,y):
    # Every order is a chain in the subset lattice. Optimize max reachable
    # residual width over all chains, with terminals counted on the cut.
    cost = [1]
    for s in range(1,1<<n):
        rows = {}
        for x,v in enumerate(y):
            rows.setdefault(x&s,[]).append(v)
        width = len({tuple(row) for row in rows.values()})
        cost.append(max(width,min(cost[s^(1<<i)] for i in range(n) if s>>i&1)))
    return cost[-1]


def scan(c):
    row,y = check(c)
    n = row['n']
    row['mtbdd'] = [mtbdd(y, order)[0] for order in
                    (range(n),tuple(reversed(range(n))))]
    if row['name']=='hidden' and n<=9:
        row['min_width'] = min_width(n,y)
    print(json.dumps(row),flush=True)
    return row


def real_case(n,r):
    pairs = real()
    def lines(w):
        assert w==b'' or w.endswith(b'\n')
        return ''.join('P' if b'fn lookup' in s else 'F' for s in w.splitlines())
    blocks = [(j%n,lines(a),lines(b)) for j,(a,b) in enumerate(pairs)]
    return ('source',blocks,r,[(1,(i*3)%7-2) for i in range(n)],8)


def main():
    for c in generated():
        scan(c)
    for n in (4,6,8,9,12):
        scan(('hidden',hidden(n),n+1,[(1,1)]*n,8))
    for n,r in [(12,231),(6,231),(12,8),(12,999),(12,430)]:
        scan(real_case(n,r))
    scan(('xor',[(0,'','F'),(1,'PF','FP')],2,[(0,-1),(0,-1)],0))
    for n in (64,128):
        blocks = hidden(n)
        counts,front,work = search(blocks,n+1,[(1,1)]*n,8)
        assert counts == dict(P=1<<(n-1),F=1<<(n-1),U=0)
        assert front == [(w,w,(1<<w)-1) for w in range(1,9)]
        separate = dict(extensions=2*n*(n-1))
        if n==64:
            c,f,separate = search(blocks,n+1,[(1,1)]*n,8,shared=False)
            assert c==counts and f==front
        print(json.dumps(dict(name='scale',n=n,counts=counts,optimal=front,
                              shared=work,separate=separate)))


if __name__=='__main__':
    assert __debug__
    main()
