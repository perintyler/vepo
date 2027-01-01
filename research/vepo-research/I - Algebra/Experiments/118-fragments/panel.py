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
        from fragments import compile_fragments
        from itertools import groupby
        recent=set(range(max(len(jobs)-3,0),len(jobs)))
        for mode,u in [('full',all_jobs),('recent',recent),('sparse',set(range(0,len(jobs),3)))]:
            w=stats[mode]
            z=compile_fragments(h,u)
            stream=[(b if b in u else None,d) for b,d in h.atoms if d is None or d in u]
            raw_runs=sum(1 for _,_ in groupby(stream))
            before_effects=sum((b!=None)+(d!=None) for b,d in h.atoms)
            after_effects=sum((b!=None)+(d!=None) for b,d in stream)
            w.update(files=1,stored=len(stream),omit=len(order)-len(stream),runs=raw_runs,
                     fragments=len(z.fragments),dynamic=sum((b,d)!=(None,None) for b,d,_ in z.fragments),
                     touches=after_effects,old=before_effects,
                     data=sum(len(text[order[i]]) for b,d,ids in z.fragments for i in ids),
                     bytes=sum(map(len,text)),wins=raw_runs>len(z.fragments))
            undo=[frozenset(),frozenset(u),frozenset(i for i in u if i%2)]
            if mode=='recent':undo=[frozenset(s) for r in range(len(recent)+1) for s in combinations(recent,r)]
            for s in sorted(set(undo),key=lambda t:(len(t),sorted(t))):
                assert [order[i] for i in z.visible(s)]==replay(all_jobs-s)
                w.update(masks=1,steps=sum(len(jobs[j]) for j in all_jobs-s),
                         checks=len(z.fragments),atom_checks=len(order))
    print(group,C)
    for k,w in stats.items():print(k,w)
