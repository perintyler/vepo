from input import *
from random import Random
from grouping import possible
from channels import Channels
rng=Random(208)
for k in (2,4):
    teams=tuple(rng.randrange(k) for i in range(len(d)))
    z=Channels(d,teams,range(len(d)))
    for ch,ts in z.tests.items():
        votes=list(dict.fromkeys((t.direct,t.need) for t in ts))
        graph={i:{j for j in range(len(votes)) if i!=j and possible(d,[v,votes[j]])} for i,v in enumerate(votes)}
        todo=set(graph)
        cc=[]
        while todo:
            seen=set()
            pending=[todo.pop()]
            while pending:
                i=pending.pop()
                if i in seen:continue
                seen.add(i)
                pending.extend(graph[i]-seen)
            todo-=seen
            if len(seen)>1: cc.append((len(seen),sum(len(graph[i]) for i in seen)//2))
        print(ch,len(votes),cc)
