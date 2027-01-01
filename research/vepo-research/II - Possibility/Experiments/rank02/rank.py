"""One indexed line over explicit complete-line alternatives with shared bits.

Blocks are (bit, zero, one), with each string a sequence of P/F line verdicts.
Only missing lines are U. Scores are (nonnegative cost, signed gain) on ones.
"""
from collections import Counter


def _schedule(n, blocks, shared):
    """Store each prefix contribution once per covering tree node."""
    t = len(blocks)
    size = 1 << max(0, (t-1).bit_length())
    tree = [[] for _ in range(2*size)]
    owners = []
    start, sums = [0]*n, [(0,0)]*n

    def interval(i, end):
        a, b = start[i]+size, end+size
        if not shared:
            for leaf in range(a,b):
                tree[leaf].append((i,sums[i]))
            return
        while a < b:
            if a & 1:
                tree[a].append((i,sums[i]))
                a += 1
            if b & 1:
                b -= 1
                tree[b].append((i,sums[i]))
            a //= 2
            b //= 2

    for j,(bit,z,o) in enumerate(blocks):
        if not 0 <= bit < n or set(z+o)-{'P','F'}:
            raise ValueError('invalid block')
        interval(bit,j)
        owners.append(sums[bit])
        a,b = sums[bit]
        sums[bit] = a+len(z), b+len(o)
        start[bit] = j+1
    for i in range(n):
        interval(i,t)
    return size,tree,owners


def search(blocks, rank, scores, budget, *, shared=True):
    if type(rank) is not int or rank <= 0 or type(budget) is not int or budget < 0:
        raise ValueError('expected positive rank and nonnegative budget')
    if any(type(c) is not int or c < 0 or type(g) is not int for c,g in scores):
        raise ValueError('invalid score')
    n = len(scores)
    size,tree,owners = _schedule(n,blocks,shared)
    counts = dict(P=0,F=0)
    best = {}
    work = dict(extensions=sum(map(len,tree)), visits=0, peak=2,
                kept=0, prefix_cells=0, scanned=sum(len(z)+len(o) for _,z,o in blocks))

    def visit(node, hist, table):
        for bit, shifts in tree[node]:
            cost, gain = scores[bit]
            h,d = Counter(),{}
            work['visits'] += 2*(len(hist)+len(table))
            if work['visits'] > 5000000:
                raise OverflowError('work limit')
            for b,shift in enumerate(shifts):
                for pos, count in hist.items():
                    if pos+shift < rank:
                        h[pos+shift] += count
                for (pos,c),(g,neg) in table.items():
                    key = pos+shift, c+cost*b
                    if key[0] >= rank or key[1] > budget:
                        continue
                    val = g+gain*b, neg-(b<<bit)
                    if key not in d or val > d[key]:
                        d[key] = val
            hist,table = h,d
            if len(h)+len(d)>20000:
                raise OverflowError('table limit')
            work['peak'] = max(work['peak'], len(h)+len(d))
            work['kept'] += len(d)
            work['prefix_cells'] += len(h)
        if node < size:
            visit(node*2,hist,table)
            visit(node*2+1,hist,table)
            return
        j = node-size
        if j >= len(blocks):
            return
        bit,z,o = blocks[j]
        cost,gain = scores[bit]
        for b,lines in enumerate((z,o)):
            # This bit was omitted on the whole path. Its prior occurrences
            # and the current variant must all take this same value.
            for offset,verdict in enumerate(lines,1):
                pos = rank - offset - owners[j][b]
                if pos not in hist:
                    continue
                counts[verdict] += hist[pos]
                if verdict != 'P':
                    continue
                for c in range(budget+1-cost*b):
                    work['visits'] += 1
                    if work['visits'] > 5000000:
                        raise OverflowError('work limit')
                    if (pos,c) in table:
                        g,neg = table[pos,c]
                        key,val = c+cost*b,(g+gain*b,neg-(b<<bit))
                        if key not in best or val>best[key]:
                            best[key]=val

    visit(1,{0:1},{(0,0):(0,0)})
    counts['U'] = (1<<n)-sum(counts.values())
    result = []
    for cost,(gain,neg) in sorted(best.items()):
        if not result or gain > result[-1][1]:
            result.append((cost,gain,-neg))
    return counts,result,work


def support(n,blocks,rank):
    """Find exact support by comparing two executions coupled on all other bits."""
    prefix = [(0,0)]*n
    events = []
    for bit,z,o in blocks:
        for b,lines in enumerate((z,o)):
            if lines:
                events.append((tuple(prefix),bit,b,lines))
        a,b = prefix[bit]
        prefix[bit] = a+len(z),b+len(o)
    events.append((tuple(prefix),None,None,None))

    def label(lines, pos):
        if lines is None:
            return 'U'
        j = rank-pos-1
        return lines[j] if 0 <= j < len(lines) else None

    visits = peak = 0
    def differs(i):
        nonlocal visits,peak
        for p,a,x,left in events:
            if (a==i and x==1) or p[i][0]>=rank:
                continue
            for q,b,y,right in events:
                if (b==i and y==0) or q[i][1]>=rank:
                    continue
                if a==b and a!=i and x!=y:
                    continue
                pairs = {(p[i][0],q[i][1])}
                for k in range(n):
                    if k==i:
                        continue
                    values = (x,) if a==k else (y,) if b==k else (0,1)
                    visits += len(pairs)*len(values)
                    if visits>5000000:
                        raise OverflowError('support work limit')
                    pairs = {(s+p[k][v],t+q[k][v]) for s,t in pairs for v in values
                             if s+p[k][v]<rank and t+q[k][v]<rank}
                    peak = max(peak,len(pairs))
                    if peak>20000:
                        raise OverflowError('pair limit')
                for s,t in pairs:
                    l,r = label(left,s),label(right,t)
                    if l and r and l!=r:
                        return True
        return False

    active = [i for i in range(n) if differs(i)]
    return active, dict(pair_visits=visits, peak_pairs=peak)
