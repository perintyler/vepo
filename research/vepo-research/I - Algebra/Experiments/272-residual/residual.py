"""Compile exact pair-of-touches costs on a trimmed route DAG."""
from collections import Counter,defaultdict
from dataclasses import dataclass

from crosscost import dot
from progress import _bits


class TooWide(ValueError):
    pass


@dataclass
class Machine:
    start: int
    stop: int
    states: dict
    matrices: dict
    probes: int

    def value(self,path):
        if not path or path[0]!=self.start or path[-1]!=self.stop:
            raise ValueError("invalid endpoints")
        costs = [0]
        for e in zip(path,path[1:]):
            costs = [min(v+w for v,w in zip(costs,col))
                     for col in zip(*self.matrices[e])]
        return min(costs)

    def best(self,tolls=None):
        """One minimum path after adding any local edge tolls."""
        best = {self.start:[(0,(self.start,))]}
        for (a,b),matrix in sorted(self.matrices.items()):
            add = 0 if tolls is None else tolls[a,b]
            nxt = [min((v+w+add,path+(b,)) for (v,path),w in zip(best[a],col))
                   for col in zip(*matrix)]
            best[b] = [min(x,y) for x,y in zip(nxt,best.get(b,nxt))]
        return min(best[self.stop])


def compile_routes(edges,masks,limit=2):
    """Vertices are topologically numbered. A mask marks one touch per set bit."""
    links = sorted(set(map(tuple,edges)))
    if not links or any(u>=v or type(masks[u,v]) is not int or masks[u,v]<0 for u,v in links):
        raise ValueError("ordered edges and nonnegative masks required")
    start,stop = links[0][0],links[-1][1]
    incoming,out = defaultdict(list),defaultdict(list)
    labels = {}
    for u,v in links:
        incoming[v].append(u)
        out[u].append(v)
        labels[u,v] = Counter(_bits(masks[u,v]))
    if set(out)-{start}!=set(incoming)-{stop}:
        raise ValueError("trim the graph to complete routes")
    if limit<1:
        raise ValueError("positive state cap required")
    states,matrices = {start:[Counter()]},{}
    probes = 0
    for v in sorted(incoming):
        candidates = [(u,x+labels[u,v],dot(x,labels[u,v]))
                      for u in incoming[v] for x in states[u]]
        suffix = [(a,b) for a,b in links if a>=v]
        cache = {}

        def margins(i,j):
            if (i,j) not in cache:
                diff = candidates[i][1].copy()
                diff.subtract(candidates[j][1])
                values = {stop:0}
                edge = {}
                for a,b in reversed(suffix):
                    z = values[b]+dot(diff,labels[a,b])
                    values[a] = max(values.get(a,z),z)
                    edge[a,b] = z
                cache[i,j] = values[v],{e for e,z in edge.items() if values[e[0]]==z}
            return cache[i,j]

        def uncovered(i,chosen):
            nonlocal probes
            probes += 1
            if i in chosen:
                return None
            flags = [margins(i,j)[1] for j in chosen]
            reached = {v:{(1<<len(flags))-1:Counter()}}
            for a,b in suffix:
                if a in reached:
                    tight = sum(1<<h for h,f in enumerate(flags) if (a,b) in f)
                    target = reached.setdefault(b,{})
                    for mask,path in reached[a].items():
                        key = mask&tight
                        if key not in target:
                            target[key] = path+labels[a,b]
            return reached[stop].get(0)

        chosen = []
        for i in range(len(candidates)):
            while (y:=uncovered(i,chosen)) is not None:
                if len(chosen)==limit:
                    raise TooWide(v,limit)
                top = i
                for j in range(len(candidates)):
                    # Is row j at least row top everywhere after pinning at y?
                    height = dot(candidates[top][1],y)-dot(candidates[j][1],y)
                    if margins(top,j)[0]==height:
                        top = j
                chosen.append(top)
        states[v] = [candidates[j][1] for j in chosen]
        for i,(u,_,cost) in enumerate(candidates):
            matrices.setdefault((u,v),[]).append(tuple(cost+margins(i,j)[0] for j in chosen))
    return Machine(start,stop,states,matrices,probes)
