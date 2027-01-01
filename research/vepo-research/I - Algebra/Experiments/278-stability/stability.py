"""Certify independent integer duration changes around a verified frontier."""
from collections import Counter

from atlas import check_frontier,product_graph
from crosscost import score
from deadlines import frequency
from portfolio import parse
from progress import _bits
from tieboxes import boxes,holes


class Region:
    def __init__(self,spec,points):
        self.prices = parse(spec)[2]
        self.points = list(map(tuple,points))
        if any(len(p)!=3 or any(type(x) is not int or x<0 for x in p) for p in self.points):
            raise ValueError("nonnegative integer triples required")
        self.graph = product_graph(spec)
        self.used,self.essential = set(),set()
        if self.graph is None:
            if self.points:
                raise ValueError("infeasible workflow")
            return
        ps,m,w,names = self.graph
        self.parts = check_frontier(ps,m,w,self.points)
        self.origin = {(i,j):(names[i],names[j]) for i,j in m if j in names}
        for f in self.parts:
            n,counts = frequency(f.nodes,f.root)
            original = Counter()
            for e,k in counts.items():
                if e in self.origin:
                    original[self.origin[e]] += k
            self.used.update(original)
            self.essential.update(e for e,z in original.items() if z==n)

    def survives(self,f,changed):
        ok = [False,True]
        for _,row in f.nodes[2:]:
            ok.append(any(ok[q] and self.origin.get(e) not in changed for e,q in row))
        return ok[f.root]

    def stable(self,intervals):
        """Return preservation of all cost triples and of every cost-to-path tie."""
        changed,discount = set(),{}
        for e,(a,b) in intervals.items():
            if e not in self.prices or type(a) is not int or type(b) is not int or not 0<=a<=self.prices[e]<=b:
                raise ValueError("interval must contain observed duration")
            if a!=b:
                changed.add(e)
            if a<self.prices[e]:
                discount[e] = a
        if self.graph is None:
            return True,True
        if self.used.intersection(discount) or self.essential & changed:
            return False,False
        exact = not bool(self.used & changed)
        if not exact and not all(self.survives(f,changed) for f in self.parts):
            return False,False
        if not discount:
            return True,exact
        ps,m,w,names = self.graph
        low = {e:discount.get(self.origin.get(e),v) for e,v in w.items()}
        top = sum(w.values())
        cap = top,top,score(Counter(f for z in m.values() for f in _bits(z)))
        gaps = holes(self.points,cap)
        nodes,roots,_ = boxes(ps,m,low,gaps+(self.points if exact else []))
        if any(roots[:len(gaps)]):
            return False,False
        return True,exact and all(nodes[r][0]==f.nodes[f.root][0]
                                   for r,f in zip(roots[len(gaps):],self.parts))
