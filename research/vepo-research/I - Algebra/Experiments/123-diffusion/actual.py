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
        if len(z.order)==58:
            from minibucket import optimize
            from switch import Switch
            for k in (2,3,4):
                r=optimize(z,k)
                try:other=optimize(z,k,arity=5)
                except OverflowError:other=None
                if other:assert (other.worst,other.count,other.volume,other.menus)==(r.worst,r.count,r.volume,r.menus)
                print(k,r.worst,r.count,r.volume,r.menus,sum(len(x)>1 for x in r.allowed),other and (other.candidates,other.visits))
                for j in (0,-1):
                    assignment=[row[j] for row in r.allowed]
                    layers=[[v for v,q in enumerate(assignment) if q==t] for t in range(k)]
                    s=Switch(h)
                    current=set(h.visible(all_jobs))
                    for row in layers:
                        for i in reversed(row):
                            for atom,state in s.flip(i):
                                assert state!=(atom in current)
                                current.symmetric_difference_update([atom])
                    assert z.worst(layers)==r.worst==s.work['changed']
                    assert current==set(h.visible([]))
