"""Recognize two min-plus terms in an implicit matrix of path dot products."""
from dataclasses import dataclass
from math import gcd


def dot(x,y):
    return sum(a*b for a,b in zip(x,y,strict=True))


def sub(x,y):
    return tuple(a-b for a,b in zip(x,y,strict=True))


def independent(rows,quadratic):
    pivots = {}
    for x in rows:
        vec = [1,*x]
        if quadratic:
            vec.extend(a*b for j,a in enumerate(x) for b in x[:j+1])
        for i in range(len(vec)):
            if not vec[i]:
                continue
            if i not in pivots:
                pivots[i] = vec
                yield x
                break
            pivot = pivots[i]
            vec = [v*pivot[i]-w*vec[i] for v,w in zip(vec,pivot)]
            divisor = gcd(*vec)
            if divisor>1:
                vec = [v//divisor for v in vec]


@dataclass(frozen=True)
class Paths:
    start: int
    stop: int
    edges: dict

    def __post_init__(self):
        if not self.edges or self.start>=self.stop:
            raise ValueError("nontrivial DAG required")
        dim = len(next(iter(self.edges.values())))
        for (u,v),x in self.edges.items():
            if not self.start<=u<v<=self.stop or len(x)!=dim or any(type(a) is not int for a in x):
                raise ValueError("ordered DAG with equal-length integer labels required")

    def basis(self,order=None,*,quadratic=False,stats=None):
        zero = (0,)*len(next(iter(self.edges.values())))
        pending = {self.start:[zero]}
        outgoing = {}
        for u,v in sorted(self.edges):
            outgoing.setdefault(u,[]).append(v)
        for u in sorted(outgoing)+[self.stop]:
            rows = pending.pop(u,[])
            if order is not None:
                rows.sort(key=lambda x:dot(x,order))
            kept = list(independent(rows,quadratic))
            if stats is not None:
                stats['retained'] = stats.get('retained',0)+len(kept)
            for v in outgoing.get(u,()):
                edge = self.edges[u,v]
                pending.setdefault(v,[]).extend(tuple(a+b for a,b in zip(x,edge)) for x in kept)
        if not kept:
            raise ValueError("no complete path")
        return kept

    def extreme(self,weight,sign=1):
        """Minimize a signed linear form, returning an actual path vector."""
        best = {self.start:(0,(0,)*len(weight))}
        for (u,v),edge in sorted(self.edges.items()):
            if u in best:
                cost,x = best[u]
                step = cost+sign*dot(edge,weight)
                if v not in best or step<best[v][0]:
                    best[v] = step,tuple(a+b for a,b in zip(x,edge))
        return best[self.stop][1]


def ends(graph,rows,cols):
    coords = [sub(c,cols[0]) for c in cols]
    def distance(pair):
        return sum(abs(dot(sub(*pair),c)) for c in coords)
    x,y = max(((a,b) for a in rows for b in rows),key=distance)
    delta = sub(x,y)
    signs = [(v>0)-(v<0) for v in (dot(delta,c) for c in coords)]
    weight = tuple(dot(col,signs) for col in zip(*coords))
    return graph.extreme(weight),graph.extreme(weight,-1)


@dataclass(frozen=True)
class Term:
    left: tuple
    right: tuple

    @property
    def constant(self):
        return -dot(self.left,self.right)

    def value(self,x,y):
        return dot(x,self.left)+dot(y,self.right)+self.constant


def certify(a,b,terms,stats=None):
    """A failed candidate returns a pair of actual path vectors."""
    first,last = terms
    for s,t in ((first,last),(last,first)):
        xs = a.basis(sub(s.left,t.left),quadratic=True,stats=stats)
        ys = b.basis(sub(s.right,t.right),quadratic=True,stats=stats)
        for x in xs:
            for y in ys:
                if stats is not None:
                    stats['checked'] = stats.get('checked',0)+1
                if min(s.value(x,y),t.value(x,y))!=dot(x,y):
                    return x,y
    return None


def recognize(a,b,stats=None):
    """Return two terms, or None iff the interaction needs more."""
    rows = a.basis(stats=stats)
    cols = b.basis(stats=stats)
    x,y = ends(a,rows,cols)
    lo,hi = ends(b,cols,rows)
    for u,v in ((lo,hi),(hi,lo)):
        terms = Term(u,x),Term(v,y)
        if certify(a,b,terms,stats) is None:
            return terms
    return None
