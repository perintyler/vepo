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
        from eliminate import solve
        try:
            previous=z.worst(z.bounded(2))
        except OverflowError:
            previous=None
        for phases,menus in ((2,False),(3,False),(4,False),(2,True),(3,True)):
            w=stats.setdefault((phases,menus),Counter())
            try:
                r=solve(z,phases,menus=menus,limit=min(500000,2000000-w['work']))
            except OverflowError:
                w.update(skip=1,unresolved=previous is None)
                continue
            if phases==2 and previous!=None:assert r.worst==previous
            for end in (0,-1):
                assignment=tuple(s[end] for s in r.allowed)
                layers=[[j for j,t in zip(z.order,assignment) if t==i] for i in range(phases)]
                assert z.worst(layers)==r.worst
                if previous==None:
                    watch=Switch(h)
                    assert sum(len(watch.flip(i)) for row in layers for i in reversed(row))==r.worst
            w.update(cases=1,work=r.candidates,opt=r.worst,baseline=z.minimum,
                     free=sum(len(a)>1 for a in r.allowed),jobs=len(jobs),ambiguous=r.count>1,
                     full=r.worst==z.minimum,resolved=previous is None,
                     tied_bits=r.count.bit_length()-1,volume_bits=r.volume.bit_length()-1)
            w['width']=max(w['width'],r.width)
    print(C)
    for k,w in stats.items():
        if w:print(k,w)
