"""Factor nonempty deadline languages at mandatory free-splice vertices."""
from collections import Counter, defaultdict
from dataclasses import dataclass


def minimize(nodes, roots, *, limit=100000):
    """Trim, determinize a union and intern exact reversed prefix languages."""
    table = [(0,()),(1,())]
    known = {frozenset():0, frozenset({1}):1}
    classes = {}

    def intern(group):
        if group in known:
            return known[group]
        if 1 in group:
            raise ValueError("inconsistent endpoints")
        if len(known)-2 >= limit:
            raise OverflowError("subsets")
        known[group] = None
        incoming = defaultdict(set)
        for k in group:
            for edge, child in nodes[k][1]:
                incoming[edge].add(child)
        arcs = tuple((e,intern(frozenset(children))) for e,children in sorted(incoming.items()))
        if arcs not in classes:
            classes[arcs] = len(table)
            table.append((sum(table[c][0] for _,c in arcs),arcs))
        known[group] = classes[arcs]
        return known[group]

    root = intern(frozenset(roots)-{0})
    return table, root


@dataclass
class Factors:
    nodes: list
    root: int
    states: dict
    mandatory: tuple
    cuts: tuple
    sizes: tuple
    unconstrained: int

    def interval(self, pos, rank):
        """Select one segment by local zero-based rank, omitting its left endpoint."""
        if not 0 <= pos < len(self.sizes) or not 0 <= rank < self.sizes[pos]:
            raise ValueError("interval or rank")
        left, = self.states[self.cuts[pos]]
        k, = self.states[self.cuts[pos+1]]
        route = []
        rank *= self.nodes[left][0]
        while k != left:
            for (a,b),child in self.nodes[k][1]:
                size = self.nodes[child][0]
                if rank < size:
                    route.append(b)
                    k = child
                    break
                rank -= size
            else:
                raise ValueError("invalid factor")
        return tuple(reversed(route))

    def select(self, choices):
        if len(choices)!=len(self.sizes):
            raise ValueError("choice count")
        return tuple(x for i,r in enumerate(choices) for x in self.interval(i,r))


def factor(nodes, roots, *, limit=100000):
    table,root = minimize(nodes,roots,limit=limit)
    if not root:
        raise ValueError("empty language")
    total = table[root][0]
    states = {-1:[1]}
    suffixes = Counter({root:1})
    use = Counter({-1:total})
    edges = defaultdict(set)
    for k in range(root,1,-1):
        count,arcs = table[k]
        v = arcs[0][0][1]
        states.setdefault(v,[]).append(k)
        use[v] += suffixes[k]*count
        for (a,b),child in arcs:
            if v!=b:
                raise ValueError("different sinks")
            edges[b].add(a)
            suffixes[child] += suffixes[k]
    mandatory = tuple(v for v in sorted(states) if use[v]==total)
    cuts = tuple(v for v in mandatory if len(states[v])==1)
    sizes = tuple(table[states[b][0]][0]//table[states[a][0]][0] for a,b in zip(cuts,cuts[1:]))
    all_paths = {-1:1}
    for v in sorted(edges):
        all_paths[v] = sum(all_paths[a] for a in edges[v])
    return Factors(table,root,states,mandatory,cuts,sizes,all_paths[cuts[-1]])
