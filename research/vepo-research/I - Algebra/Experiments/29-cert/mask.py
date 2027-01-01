"""Untrusted worker masks prioritize rows. Acceptance uses only actual rows."""
from collections import deque, Counter
from itertools import combinations, product

from certain import challenge, distances, observe


def proof(rows,tips=(0,1)):
    named=sorted({*tips,*rows}.union(*(set(ns) for ns in rows.values())))
    ranks={v:i for i,v in enumerate(named)}
    g=[tuple(ranks[y] for y in rows.get(x,())) for x in named]
    xs=tuple(ranks[t] for t in tips)
    unknown=[ranks[x] for x in named if x not in rows]
    if challenge(g,unknown,xs) is not None:
        return None
    heads,plan,raw=observe(distances(g),xs)
    return (tuple(named[j] for j in heads),None if plan is None else named[plan],
            None if raw is None else named[raw])


def hints(read,order,bits=None,tips=(0,1)):
    """Breadth-first through marked incident edges, retaining all read edges."""
    queue=deque(tips)
    chosen=set(queue)
    result={}
    for i in range(len(order)):
        if not queue:
            raise ValueError('unreachable row')
        v=queue.popleft()
        ps=tuple(read(v))
        result[v]=ps
        for w in ps:
            if w in chosen:
                continue
            if bits is None:
                hit=int(w in order)
                yield hit
            else:
                hit=next(bits,0)
            if hit:
                queue.append(w)
                chosen.add(w)
    if bits is not None:
        yield result
    elif set(result)!=set(order):
        raise ValueError('incomplete plan')


def check_hint(graph,marked):
    words=list(hints(graph.__getitem__,marked))
    rows,=hints(graph.__getitem__,range(len(marked)),iter(words))
    assert frozenset(rows)==frozenset(marked)
    assert len(words)<=2*len(marked)
    assert proof(rows)==observe(distances(graph),(0,1))
    return len(words)


def subsets(universe,limit):
    for n in range(limit+1):
        yield from combinations(universe,n)


def discoverable(g,selected):
    seen={0,1}
    while True:
        nxt=seen.union(*(set(g[v]) for v in selected if v in seen))
        if nxt==seen:
            return set(selected)<=seen
        seen=nxt


def opt(graph,extra,stats):
    best=None
    # Both tips necessary on these incomparable inputs.
    for other in subsets(range(2,len(graph)),extra):
        selected=(0,1,*other)
        if not discoverable(graph,selected):
            continue
        stats['plans']+=1
        rows={v:graph[v] for v in selected}
        if proof(rows) is not None:
            if best is None:
                best=selected
            stats['certificates']+=1
    return best


def cover():
    stats=Counter()
    # Two elements and three sets, including empty and duplicate sets.
    for sets in product(range(4),repeat=3):
        if sets[0]|sets[1]|sets[2]!=3:
            continue
        g=[(2,3,4,5,6),(2,3,4)]
        for s in sets:
            g.append(tuple(5+i for i in range(2) if s>>i&1))
        g.extend([(),()])
        best=opt(g,5,stats)
        assert len(best)==2+(1 if 3 in sets else 2)
        stats['instances']+=1
    print('cover',dict(stats))


def tree(h,index):
    size=2**(h+1)-1
    r,s=2,2+size
    g=[(r,s),(r,)]+[()]*(2*size)
    for root in (r,s):
        for i in range(2**h-1):
            g[root+i]=(root+2*i+1,root+2*i+2)
    leaf=r+2**h-1+index
    g[leaf]=(s,)
    marked={0,1}
    while leaf>r:
        marked.add(leaf)
        leaf=r+(leaf-r-1)//2
    marked.add(r)
    return g,marked


def online():
    stats=Counter()
    for h in range(3):
        for j in range(1<<h):
            graph,marked=tree(h,j)
            best=opt(graph,h+1,stats)
            assert len(best)==h+3
            stats['hint_bits']+=check_hint(graph,marked)
            stats['instances']+=1
    for h in range(3,7):
        for j in range(1<<h):
            g,marked=tree(h,j)
            words=list(hints(g.__getitem__,marked))
            rows,=hints(g.__getitem__,range(len(marked)),iter(words))
            assert proof(rows)==((0,1),2,2)
            stats['larger']+=1
            for bad in range(len(words)):
                bits=words.copy()
                bits[bad]^=1
                try:
                    proposal,=hints(g.__getitem__,range(len(marked)),iter(bits))
                    answer=proof(proposal)
                    if answer is not None:
                        assert answer==((0,1),2,2)
                        stats['safe']+=1
                    else:
                        stats['rejected']+=1
                except ValueError:
                    stats['malformed']+=1
    print('binary',dict(stats))


if __name__=='__main__':
    cover()
    online()
