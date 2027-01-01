from git_line_order import lines,matches,load
from collections import Counter,defaultdict
from undo import History
from itertools import combinations
ids,_,regular,opaque,source=load()
print(ids[-1],len(regular),len(opaque),source)
for group in (False,True):
    C=Counter()
    stats={k:Counter() for k in ('tip','recent','priced')}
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
        recent=list(range(max(len(jobs)-3,0),len(jobs)))
        offers=[({i},2) for i in range(0,len(jobs),3)]
        price=h.optimize([1]*len(jobs),offers)
        for mode,keep in [('tip',h.core),('recent',h.retain(({i} for i in recent))),('priced',price.kept)]:
            w=stats[mode]
            assert replay(keep,w)==live
            policy=h.policy(keep)
            w.update(eliminated=len(jobs)-len(keep),improved=keep!=all_jobs,
                     independent=sum(not p for p in policy),obligations=sum(map(len,policy)))
            if mode=='recent':
                undos=[set(s) for r in range(1,len(recent)+1) for s in combinations(recent,r)]
            elif mode=='priced':
                w.update(offers=len(offers),grants=len(price.granted),net=price.net)
                assert all((i in price.granted)==(not policy[next(iter(s))]) for i,(s,_) in enumerate(offers))
                undos=[{3*i for i in price.granted}]
            else:
                undos=[h.repair(keep,recent)]
            for undo in undos:
                assert replay(keep-undo)==replay(all_jobs-undo)
                w.update(rollbacks=1)
    print(group,C)
    for k,w in stats.items():print(k,w)
