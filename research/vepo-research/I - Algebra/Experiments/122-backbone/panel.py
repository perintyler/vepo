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
        from backbone import freedom
        from eliminate import _order
        for k in (2,3,4):
            w=stats.setdefault(k,Counter())
            lim=min(500000,2000000-max(w['work'],w['local']))
            size=sum(k**(1+len(s)) for _,s in _order(z))
            if size>lim:
                w.update(dense_skip=1)
                print('dense',len(z.order),k,size)
                continue
            try:r=freedom(z,k,limit=lim)
            except OverflowError:
                w.update(menu_skip=1)
                continue
            for end in (0,-1):
                choices=[a[end] for a in r.allowed]
                layers=[[v for v,b in zip(z.order,choices) if b==i] for i in range(k)]
                assert z.worst(layers)==r.cost
            w.update(work=r.dense,local=r.local,files=1,baseline=z.minimum,opt=r.cost,
                     jobs=len(jobs),unforced=sum(len(a)>1 for a in r.choices),
                     free=sum(len(a)>1 for a in r.allowed),coordinated=r.count>r.volume,
                     bits=r.volume.bit_length()-1)
    print(C)
    for k in (2,3,4):print(k,stats[k])
