"""Compile real file coverage separately from scheduling masks."""
from dataclasses import dataclass

from routecover import covers
from synclabel import forbidden


@dataclass
class Product:
    parents: list
    masks: dict
    weights: dict
    alphabet: int
    node: list
    child: dict

    def args(self):
        return self.parents, self.masks, self.weights, self.alphabet

    def lift(self, path):
        v = -1
        route = []
        for j in path:
            v = self.child[v, j]
            route.append(v)
        if v not in self.parents[-1]:
            raise ValueError("infeasible")
        return tuple(route)+(len(self.node),)

    def decode(self, path):
        if not path or path[-1] != len(self.node):
            raise ValueError("terminal")
        result = tuple(self.node[i] for i in path[:-1])
        if self.lift(result) != tuple(path):
            raise ValueError("route")
        return result


def compile_routes(parents, masks, weights, target, labels, *, limit=100000):
    if target < 0:
        raise ValueError("support")
    sink = len(parents)-1
    out = {i: [] for i in range(-1, sink+1)}
    for j, row in enumerate(parents):
        for i in row:
            e = i, j
            if (not -1 <= i < j or masks[e] < 0 or labels[e] < 0
                    or weights[e] < 0 or type(weights[e]) is not int):
                raise ValueError("invalid arc")
            if not masks[e] & ~target:
                out[i].append(j)
    if any(not labels[a] & labels[b] for a, b in covers(parents, masks)[0]):
        raise ValueError("missing cover")
    if any(labels[a] & labels[b] for a, b in forbidden(parents, masks)[0]):
        raise ValueError("extra comparison")

    must = {sink: 0}
    may = {sink: 0}
    for i in reversed(range(-1, sink)):
        for j in out[i]:
            if j in must:
                must[i] = must.get(i, target) & (masks[i, j] | must[j])
                may[i] = may.get(i, 0) | masks[i, j] | may[j]

    nodes, rows, times, code, child = [], [], {}, {}, {}
    alphabet = moves = 0
    pending = {i: {} for i in range(-1, sink+1)}
    if -1 in must and not target & ~may[-1]:
        pending[-1][target & ~must[-1]] = []
    for i in range(-1, sink+1):
        for missing, preds in pending[i].items():
            v = len(nodes) if i >= 0 else -1
            if i >= 0:
                nodes.append(i)
                rows.append([u for u, _ in preds])
                for u, e in preds:
                    times[u, v] = weights[e]
                    code[u, v] = labels[e]
                    alphabet |= labels[e]
                    child[u, i] = v
            for j in out[i]:
                if j not in must:
                    continue
                moves += 1
                if moves > limit:
                    raise OverflowError("product")
                need = missing & ~(masks[i, j] | must[j])
                if not need & ~may[j]:
                    pending[j].setdefault(need, []).append((v, (i, j)))
    rows.append([])
    if pending[sink]:
        step = len(nodes)-1, len(nodes)
        rows[-1].append(step[0])
        code[step] = alphabet
        times[step] = 0
    return Product(rows, code, times, alphabet, nodes, child)
