"""Identify an unknown footprint with at most two dependencies per path."""
from collections import Counter
from itertools import combinations


def split(states,paths):
    edges=[s & states for s in paths]
    if len(states)<=3:
        return next([i] for i,e in enumerate(edges) if e and e!=states)
    target=len(states)//2
    remaining=set().union(*edges)
    options={0:[]}
    while remaining:
        v=min(remaining)
        component={v}
        parts={0:[]}
        private=next((i for i,e in enumerate(edges) if e=={v}),None)
        if private is not None:
            parts[1]=[private]
        queue=[]
        while True:
            pos=next((i for i,e in enumerate(edges) if e&component and e-component),None)
            if pos is None:
                break
            component.update(edges[pos])
            queue.append(pos)
            parts[len(component)]=queue.copy()
        remaining-=component
        options={a+b:x+y for a,x in options.items() for b,y in parts.items() if a+b<=target}
        if target in options:
            return options[target]
    raise AssertionError((states,paths))


def plan(states,paths,depth=0):
    if len(states)==1:
        loss=next(iter(states))
        return {loss:((),tuple(i for i,e in enumerate(paths) if loss not in e))}
    query=tuple(split(states,paths))
    hit=states&set().union(*(paths[i] for i in query))
    assert hit and hit!=states
    assert abs(2*len(hit)-len(states))<=1
    answers=plan(hit,paths)|plan(states-hit,paths)
    return {s:((query,*prefix),last) for s,(prefix,last) in answers.items()}


def verify(n,paths):
    states=set(range(n+1))
    code=plan(states,paths)
    words=set()
    for s,(prefix,last) in code.items():
        history=tuple(any(s in paths[i] for i in q) for q in prefix)
        assert set(last)=={i for i,e in enumerate(paths) if s not in e}
        assert history not in words
        words.add(history)
    assert max(map(len,words))==n.bit_length()


def exhaustive():
    stats=Counter()
    for n in range(1,6):
        candidates=[set(e) for size in (1,2) for e in combinations(range(1,n+1),size)]
        for subset in range(1<<len(candidates)):
            paths=[e for i,e in enumerate(candidates) if subset>>i&1]
            footprints={tuple(j for j,e in enumerate(paths) if s in e) for s in range(n+1)}
            if len(footprints)!=n+1:
                continue
            verify(n,paths)
            stats[n]+=1
    print(dict(stats),sum(stats.values()))


if __name__=='__main__':
    exhaustive()
