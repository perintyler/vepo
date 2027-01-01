from git_line_order import lines,matches,load
from collections import Counter,defaultdict
from undo import History
from itertools import combinations
ids,_,regular,opaque,source=load()
print(ids[-1],len(regular),len(opaque),source)
for group in (True,):
    C=Counter()
    stats={k:Counter() for k in ('full','recent','sparse')}
    for path,versions in sorted(regular.items()):
        base=lines(versions[0][1])
        text=list(base)
        atoms=[[None,None] for _ in base]
        live=list(range(len(base)))
        before=defaultdict(list)
        before[None].extend(live)
        jobs=[]
        for _,raw in versions[1:]:
            old=[text[i] for i in live]
            new=lines(raw)
            result=[]
            a=b=0
            last=len(jobs)
            for i,j in list(matches(old,new))+[(len(old),len(new))]:
                if a!=i or b!=j:
                    if not group or len(jobs)==last:jobs.append([])
                    k=len(jobs)-1
                    for dead in live[a:i]:
                        assert atoms[dead][1] is None
                        atoms[dead][1]=k
                        jobs[k].append((dead,False))
                    for value in new[b:j]:
                        fresh=len(atoms)
                        text.append(value)
                        atoms.append([k,None])
                        before[live[i] if i<len(live) else None].append(fresh)
                        result.append(fresh)
                        jobs[k].append((fresh,True))
                if i<len(live):result.append(live[i])
                a,b=i+1,j+1
            assert b''.join(text[i] for i in result)==raw
            live=result
            C.update(transitions=1)
        stack=[(i,False) for i in reversed(before[None])]
        order=[]
        while stack:
            i,emit=stack.pop()
            if emit:order.append(i)
            else:
                stack.append((i,True))
                stack.extend((j,False) for j in reversed(before[i]))
        assert len(order)==len(atoms)
        h=History(len(jobs),[atoms[i] for i in order])
        all_jobs=frozenset(range(len(jobs)))
        def replay(keep,w=None):
            active=set(range(len(base)))
            for k in sorted(keep):
                for atom,new in jobs[k]:
                    if new:active.add(atom)
                    else:active.discard(atom)
                if w is not None:w.update(steps=len(jobs[k]),jobs=1)
            return [i for i in order if i in active]
        assert replay(all_jobs,C)==live
        C.update(files=1,atoms=len(atoms),mutable=bool(jobs))
        from switch import Switch
        from random import Random
        incident=[[] for _ in jobs]
        for i,t in enumerate(h.atoms):
            for a in t:
                if a!=None:incident[a].append(i)
        watch=Switch(h)
        seq=list(range(len(jobs)))
        rng=Random(119)
        random=seq[:];rng.shuffle(random)
        C.update(flips_bound=watch.routing.limit,
                 pairs=sum(map(len,watch.routing.outgoing)))
        C['peak']=max(C['peak'],watch.routing.limit)
        for mode,walk in [('ordered',seq[::-1]+seq),('random',random+random)]:
            w=stats.setdefault(mode,Counter())
            watch.work=w
            active=set(all_jobs)
            cur=set(h.visible(active))
            for job in walk:
                active.symmetric_difference_update([job])
                result=watch.flip(job)
                grouped={h.atoms[i] for i in incident[job] if None not in h.atoms[i]}
                w.update(atom_scan=len(incident[job]),pair_scan=len(grouped))
                w['max_scan']=max(w['max_scan'],len(grouped))
                truth={}
                for i in incident[job]:
                    a,b=h.atoms[i]
                    visible=(a is None or a in active) and b not in active
                    if visible!=(i in cur):
                        truth[i]=visible
                        if visible:cur.add(i)
                        else:cur.remove(i)
                assert len(result)==len(truth) and dict(result)==truth
            assert cur==set(h.visible(all_jobs))
    print(group,C)
    for k in ('ordered','random'):print(k,stats[k])
