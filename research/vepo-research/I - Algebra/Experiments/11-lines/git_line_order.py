"""Replay line scheduling on the pinned Git history. Requires Python 3.13."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import pairwise
import json
import subprocess

from git_replay import TIP, changes, git
from guards import prefixes
from line_order import END, START, File, Hunk

def lines(data):
    rows=data.split(b'\n')
    return [s+b'\n' for s in rows[:-1]] + ([rows[-1]] if rows[-1] else [])


def matches(a,b):
    start = 0
    while start<min(len(a),len(b)) and a[start]==b[start]:
        yield start,start
        start+=1
    x,y=len(a),len(b)
    while min(x,y)>start and a[x-1]==b[y-1]:
        x-=1
        y-=1
    ma,mb=Counter(a[start:x]),Counter(b[start:y])
    target={b[i]:i for i in range(start,y) if mb[b[i]]==1}
    vals, paths, nodes = [], [], []
    for i in range(start,x):
        if ma[a[i]]==1 and a[i] in target:
            j=target[a[i]]
            k=bisect_left(vals,j)
            nodes.append((i,j,paths[k-1] if k else None))
            vals[k:k+1]=[j]
            paths[k:k+1]=[len(nodes)-1]
    chain=[]
    cursor=paths[-1] if paths else None
    while cursor is not None:
        i,j,cursor=nodes[cursor]
        chain.append((i,j))
    yield from reversed(chain)
    yield from zip(range(x,len(a)),range(y,len(b)))

def reach(n, edges):
    result = [set() for _ in range(n)]
    for a,b in edges:
        assert a<b
        result[a].add(b)
    for a in reversed(range(n)):
        for j in tuple(result[a]):
            result[a].update(result[j])
    return {(a,b) for a in range(n) for b in result[a]}

def load():
    ids=git('rev-list','--reverse','--first-parent',TIP).decode().splitlines()
    paths=defaultdict(list)
    for j,(a,b) in enumerate(zip([None]+ids,ids)):
        for p,old,new in changes(a,b):
            assert old==(paths[p][-1][1] if paths[p] else None)
            paths[p].append((j,new))
    aliases={q for p in paths for a in prefixes(p) if a in paths for q in (p,a)}
    cache,regular,opaque={}, {}, {}
    budget=64*1024*1024
    counts=Counter()
    with subprocess.Popen(['git','--no-replace-objects','cat-file','--batch'],
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE) as cat:
        for p,events in sorted(paths.items()):
            versions=[]
            records=0
            reason=None
            for j,leaf in events:
                if p in aliases:
                    reason='prefix'
                    break
                if leaf is None or leaf.mode not in (0o100644,0o100755) or leaf.mode!=events[0][1].mode:
                    reason='lifecycle'
                    break
                oid=leaf.oid
                if oid not in cache:
                    cat.stdin.write(oid+b'\n')
                    cat.stdin.flush()
                    name,kind,size=cat.stdout.readline().split()
                    assert name==oid and kind==b'blob'
                    raw=cat.stdout.read(int(size))
                    assert len(raw)==int(size) and cat.stdout.read(1)==b'\n'
                    counts['blob_reads']+=1
                    budget-=len(raw)
                    cache[oid]=raw if budget>=0 else None
                data=cache[oid]
                if data is None or len(data)>262144 or b'\0' in data:
                    reason='blob'
                    break
                length=len(lines(data))
                records+=length
                if length>4096 or records>100000:
                    reason='records'
                    break
                versions.append((j,data))
            if reason:
                counts[reason]+=1
                opaque[p]=events
            else:
                regular[p]=versions
        cat.stdin.close()
        assert cat.wait()==0 and budget>=0
    counts['unique_bytes'] = 67108864-budget
    return ids, paths, regular, opaque, counts


def metrics(n,edges):
    closure=reach(n,edges)
    before=[set() for _ in range(n)]
    for a,b in edges:
        before[b].add(a)
    depth=[]
    for j in range(n):
        depth.append(1+max((depth[p] for p in before[j]),default=0))
    after=[[] for _ in range(n)]
    for a,b in sorted(closure):
        after[a].append(b)
    # Minimum chain cover via bipartite matching on the strict order.
    match={}
    def extend(j,seen):
        for k in after[j]:
            if k not in seen:
                seen.add(k)
                if k not in match or extend(match[k],seen):
                    match[k]=j
                    return True
        return False
    width=n-sum(extend(j,set()) for j in range(n))
    rank={}
    for counter in range(n):
        j=max(j for j in range(n) if j not in rank and before[j]<=rank.keys())
        rank[j]=counter
    return closure, rank, dict(edges=len(edges), ordered_pairs=len(closure),
                               height=max(depth), width=width)


def serial(paths):
    return {(a,b) for events in paths.values() for (a,_),(b,_) in zip(events,events[1:])}

def packets(versions,r,edges,amount):
    first,raw=versions[0]
    state=File(first,lines(raw))
    assert state.read()==raw
    result={}
    amount['fresh']+=len(lines(raw))+1
    for job,raw in versions[1:]:
        view=list(state.items())
        names=[START]+[t for t,_ in view]+[END]
        old=[v for _,v in view]
        new=lines(raw)
        hunks=[]
        a=b=0
        for i,j in list(matches(old,new))+[(len(old),len(new))]:
            if a!=i or b!=j:
                low=max(0,1+a-r)
                high=min(len(names),1+i+r)
                hunks.append(Hunk(tuple(names[low:high]),1+a-low,1+i-low,tuple(new[b:j])))
                amount['killed']+=i-a+1
                amount['fresh']+=j-b+1
            a,b=i+1,j+1
        amount['read']+=len({pair for h in hunks for pair in pairwise(h.span)})
        result[job]=hunks
        deps=state.apply(job,hunks)
        edges.update((u,job) for u in deps)
        assert state.read()==raw
    return result


def replay(versions,ops,rank):
    first,raw=versions[0]
    state=File(first,lines(raw))
    for job in sorted(ops,key=lambda j:rank[j]):
        state.apply(job,ops[job])
    assert state.read()==versions[-1][1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--context', type=int, choices=(1, 3), default=3)
    parser.add_argument('--schedule', action='store_true', help='include ordered commit IDs')
    args = parser.parse_args()
    if not __debug__:
        parser.error('replay requires assertions enabled')

    ids, paths, regular, opaque, costs = load()
    n = len(ids)
    base, _, baseline = metrics(n, serial(paths))
    edges = serial(opaque)
    amount = Counter()
    calls = {p: packets(v, args.context, edges, amount) for p, v in regular.items()}
    closure, rank, compiled = metrics(n, edges)
    assert closure <= base
    for p, versions in regular.items():
        replay(versions, calls[p], rank)
    assert all(rank[i] < rank[j] for i, j in serial(opaque))

    result = dict(tip=TIP, commits=n, context=args.context, whole_file=baseline,
                  guarded_lines=compiled, line_paths=len(regular),
                  serial_paths=len(opaque), recorded_versions=sum(map(len, regular.values())),
                  input=costs, adjacency_operations=amount)
    if args.schedule:
        result['schedule'] = [ids[j] for j in sorted(rank, key=rank.get)]
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
