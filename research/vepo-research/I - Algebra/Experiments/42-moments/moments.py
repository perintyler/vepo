"""Exact weighted observations on independently sampled selector and literal routes.

Position selector i >= 0. Literal c is ~c. Reserve letter q-1 for the baseline.
"""
from collections import defaultdict
from fractions import Fraction
from itertools import combinations,product


def tests(m,q,k):
    for s in range(min(m,k)+1):
        for pos in combinations(range(m),s):
            for colors in product(range(q-1),repeat=s):
                yield tuple(zip(pos,colors))


def pull(route,event):
    required={}
    for j,c in event:
        i=route[j]
        if i<0:
            if ~i!=c:
                return None
        elif i in required and required[i]!=c:
            return None
        else:
            required[i]=c
    return tuple(sorted(required.items()))


def column(route,q,k):
    result={}
    for event in tests(len(route),q,k):
        inputs=pull(route,event)
        if inputs is not None:
            result[event,inputs]=1
    return result


def add(dst,scale,src):
    for i,a in src.items():
        v=dst.get(i,0)+scale*a
        if v:
            dst[i]=v
        else:
            dst.pop(i,None)


def matrix(distribution,q,k):
    result={}
    for row,weight in distribution.items():
        add(result,weight,column(row,q,k))
    return result


def compose(before,after):
    rows=defaultdict(dict)
    for (mid,source),x in before.items():
        rows[mid][source]=x
    entries=defaultdict(Fraction)
    for (dest,mid),y in after.items():
        for source,x in rows[mid].items():
            entries[dest,source]+=x*y
    return {i:x for i,x in entries.items() if x}


def witness(left,right,n,q):
    # Pick a nonzero coefficient of least input support. Assign its named colors
    # and leave every other input at baseline. No smaller monomial can interfere.
    diff=left.copy()
    add(diff,-1,right)
    if not diff:
        return None
    event,inputs=min(diff,key=lambda key:len(key[1]))
    x=[q-1]*n
    for i,c in inputs:
        x[i]=c
    return tuple(x),event,diff[event,inputs]


class Basis:
    """Coordinate vectors remain fixed when an original column leaves."""
    def __init__(self):
        self.pivots={}

    def express(self,vector,key):
        row=vector.copy()
        coords={key:1}
        while row:
            pivot=min(row)
            coeff=row[pivot]
            if pivot not in self.pivots:
                r=Fraction(1,1)/coeff
                self.pivots[pivot]=({x:r*y for x,y in row.items()},
                                    {x:r*y for x,y in coords.items()})
                return None
            prior,relation=self.pivots[pivot]
            add(row,-coeff,prior)
            add(coords,-coeff,relation)
        return coords

    def exchange(self,leaving,relation):
        for _,coords in self.pivots.values():
            if leaving in coords:
                add(coords,-coords[leaving]/relation[leaving],relation)


def reduce_support(stream,q,k):
    """One pass over nonnegative rational weights. Preserve total mass exactly."""
    basis=Basis()
    kept={}
    for j,(row,weight) in enumerate(stream):
        if not isinstance(weight,(int,Fraction)) or weight<0:
            raise ValueError("nonnegative rational weight required")
        if not weight:
            continue
        relation=basis.express(column(row,q,k),j)
        kept[j]=[row,Fraction(weight)]
        if relation is None:
            continue
        step,leaving=min((kept[i][1]/c,i) for i,c in relation.items() if c>0)
        for i,c in relation.items():
            kept[i][1]-=step*c
        assert kept[leaving][1]==0
        del kept[leaving]
        if leaving!=j:
            basis.exchange(leaving,relation)
    return {row:weight for row,weight in kept.values() if weight}


def rank(columns):
    b=Basis()
    for j,col in enumerate(columns):
        b.express(col,j)
    return len(b.pivots)
