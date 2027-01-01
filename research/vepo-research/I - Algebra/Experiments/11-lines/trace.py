"""Offline line identity reconstruction from immutable typed Git transitions."""
from bisect import bisect_left
from collections import Counter, defaultdict
from pathlib import Path
import subprocess, sys
sys.path.insert(0,str(Path('research/delta-algebra').resolve()))
from git_replay import TIP, git, changes
from guards import prefixes
from interval import reach, constrain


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


def reconstruct(versions, placement):
    data, birth, death, tape, live = [], [], [], [], []
    hunks=defaultdict(list)
    prior=[]
    for job, body in versions:
        new=lines(body)
        keep=list(matches(prior,new))
        after=[]
        pos={t:i for i,t in enumerate(tape)}
        inserts=defaultdict(list)
        a=b=0
        for i,j in keep+[(len(prior),len(new))]:
            if a<i or b<j:
                hunks[job].append((live,a,i))
                for t in live[a:i]:
                    assert death[t] is None
                    death[t]=job
                at = ((pos[live[a-1]]+1 if a else 0) if placement=='left'
                      else (pos[live[i]] if i<len(live) else len(tape)))
                for line in new[b:j]:
                    t=len(data)
                    inserts[at].append(t)
                    after.append(t)
                    data.append(line)
                    birth.append(job)
                    death.append(None)
            if i<len(prior):
                after.append(live[i])
            a,b=i+1,j+1
        if inserts:
            result=[]
            for k,t in enumerate(tape):
                result.extend(inserts.get(k,()))
                result.append(t)
            result.extend(inserts.get(len(tape),()))
            tape=result
        assert b''.join(data[t] for t in after)==body
        prior,live=new,after
    return tape,data,birth,death,hunks


def prepare(versions,placement,radius,edges,stats):
    tape,data,birth,death,hunks=reconstruct(versions,placement)
    start=versions[0][0]
    edges.update((start,j) for j,_ in versions[1:])
    stats['jobs']+=len(versions)
    stats['tokens']+=len(tape)
    stats['payload']+=sum(map(len,data))
    pos={t:i for i,t in enumerate(tape)}
    requirements=defaultdict(list)
    for t in tape:
        if death[t] is not None:
            edges.add((birth[t],death[t]))
    for job,groups in hunks.items():
        if job==start:
            continue
        for live,a,i in groups:
            stats['hunks']+=1
            if not radius:
                for t in live[a:i]:
                    requirements[job].append((pos[t],pos[t]+1,(t,)))
            else:
                lo = pos[live[a-radius]] if a>=radius else 0
                hi = pos[live[i+radius-1]]+1 if i+radius<=len(live) else len(tape)
                required = tuple(live[max(a-radius,0):i+radius])
                requirements[job].append((lo,hi,required))
                yes=set(required)
                for t in tape[lo:hi]:
                    constrain(edges,birth[t],death[t],job,t in yes)
    stats['spans']+=sum(map(len,requirements.values()))
    stats['incidence']+=sum(hi-lo for items in requirements.values() for lo,hi,_ in items)
    return tape,data,birth,death,requirements


def check(trace,versions,rank,chronological):
    tape,data,birth,death,guards=trace
    add,remove=defaultdict(list),defaultdict(list)
    for t in tape:
        add[birth[t]].append(t)
        if death[t] is not None:
            remove[death[t]].append(t)
    present=set()
    for j,body in sorted(versions,key=lambda x:rank[x[0]]):
        for lo,hi,want in guards[j]:
            assert tuple(t for t in tape[lo:hi] if t in present)==want
        for t in remove[j]:
            present.remove(t)
        present.update(add[j])
        if chronological or j==versions[-1][0] and rank[j]==max(rank[k] for k,_ in versions):
            assert b''.join(data[t] for t in tape if t in present)==body
    assert b''.join(data[t] for t in tape if t in present)==versions[-1][1]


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
    print('source',len(paths),len(regular),len(opaque),dict(counts),'unique bytes',67108864-budget,flush=True)
    return len(ids), paths, regular, opaque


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
    print('edges pairs height width inversions',len(edges),len(closure),max(depth),width,
          sum(rank[i]>rank[j] for j in range(n) for i in range(j)))
    return closure,rank


def serial(paths):
    return {(a,b) for events in paths.values() for (a,_),(b,_) in zip(events,events[1:])}


def main():
    n,paths,regular,opaque=load()
    basic=serial(paths)
    original,_=metrics(n,basic)
    for radius in (0,1,3):
        prior=None
        for placement in ('left','right'):
            edges=serial(opaque)
            stats=Counter()
            traces={p:prepare(v,placement,radius,edges,stats) for p,v in regular.items()}
            print(radius,placement,dict(stats))
            closure,rank=metrics(n,edges)
            assert closure<=original
            print('lost adjacent touches',len(basic-closure),'policy delta',
                  len(prior^closure) if prior is not None else '-')
            prior=closure
            for p,trace in traces.items():
                check(trace,regular[p],range(n),True)
                check(trace,regular[p],rank,False)
            print('verified',sum(map(len,regular.values())),flush=True)

if __name__=='__main__':
    main()
