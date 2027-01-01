"""Extract independent job intervals from an already checked portfolio mode."""
from collections import defaultdict
from dataclasses import dataclass

from portfolio import check


@dataclass(frozen=True)
class Window:
    start: int
    stop: int
    count: int
    edges: frozenset

    def first(self):
        nxt = {}
        for a,b in self.edges:
            nxt[a] = min(b,nxt.get(a,b))
        path = [self.start]
        while path[-1] != self.stop:
            path.append(nxt[path[-1]])
        return tuple(path)

    def valid(self,path):
        return (bool(path) and path[0]==self.start and path[-1]==self.stop
                and all(type(v) is int for v in path)
                and all(e in self.edges for e in zip(path,path[1:])))


def split(edges,sink):
    links = sorted(set(map(tuple,edges)))
    if any(not -1<=a<b<=sink for a,b in links):
        raise ValueError("invalid edge")
    left,right = defaultdict(int,{-1:1}),defaultdict(int,{sink:1})
    for a,b in links:
        left[b] += left[a]
    for a,b in reversed(links):
        right[a] += right[b]
    if not left[sink]:
        raise ValueError("no route")
    cuts = [v for v in sorted(left) if left[v]*right[v]==left[sink]]
    result = {}
    slot = 0
    buckets = defaultdict(set)
    for a,b in links:
        if not left[a] or not right[b]:
            continue
        while a>=cuts[slot+1]:
            slot += 1
        buckets[slot].add((a,b))
    for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
        result[a,b] = Window(a,b,left[b]//left[a],frozenset(buckets[i]))
    return result


def dispatch(spec,program,mode):
    check(spec,program)
    if not 0<=mode<len(program["modes"]):
        raise ValueError("mode")
    return split(program["modes"][mode],len(spec["jobs"])-1)


def assemble(windows,choices):
    """Check each submitted local path. Fill unassigned windows lexicographically."""
    if not choices.keys()<=windows.keys():
        raise ValueError("unknown window")
    result = [-1]
    for cut,window in sorted(windows.items()):
        path = choices[cut] if cut in choices else window.first()
        if not window.valid(path) or path[0]!=result[-1]:
            raise ValueError("local plan")
        result.extend(path[1:])
    return tuple(result[1:])
