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
        from waves import schedule
        from random import Random
        z=schedule(h,all_jobs,[])
        C['depth']=max(C['depth'],len(z.layers))
        C['width_seen']=max(C['width_seen'],max(map(len,z.layers),default=0))
        C.update(phases=len(z.layers),pre=len(z.required),covers=len(z.covers()),
                 optimal=z.minimum,one=z.worst(z.bounded(1)))
        def check(schedule):
            schedule=tuple(schedule)
            seen=Switch(h)
            changes=sum(len(seen.flip(i)) for i in schedule)
            assert changes==z.worst([(i,) for i in schedule])
            return changes
        random=list(range(len(jobs)));Random(119).shuffle(random)
        assert check([i for row in z.layers for i in reversed(row)])==z.minimum
        assert check(reversed(range(len(jobs))))==z.worst(z.bounded(1))
        C.update(random=check(random))
        try:
            w=Counter()
            phases=z.bounded(2,work=w)
        except OverflowError:
            C.update(abstain=1)
        else:
            cost=z.worst(phases)
            assert cost==check([i for row in phases for i in reversed(row)])
            C.update(two=cost,solved=1,baseline=z.minimum,matched=cost==z.minimum,choices=w['choices'])
            C['frontier']=max(C['frontier'],w['peak'])
    print(group,C)
