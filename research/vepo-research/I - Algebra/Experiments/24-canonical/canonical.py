"""Canonical winner columns with missing coordinates and ordered ties."""
from fractions import Fraction as Q
from math import inf, lcm
from ancestor_color import Kind


def dot(left, right):
    return sum(a*b for a,b in zip(left,right,strict=True))


def interior(points):
    """Canonical relative interior of the convex hull of a finite point set.

    At each step expose an extreme point outside the affine span so far.
    Input points may include arbitrary redundant points. The choices depend
    only on the convex hull. At most dimension + 1 points are needed.
    """
    start = min(points)
    chosen = [start]
    basis = {}
    for i in range(len(start)):
        # A fresh row added at a later iteration can pivot at an earlier
        # coordinate. Restart the search for a violated span equation.
        for j in range(len(start)):
            if j in basis:
                continue
            direction = [Q(0)]*len(start)
            direction[j] = Q(1)
            for pivot, row in reversed(list(basis.items())):
                direction[pivot] = -dot(direction, row)
            value = dot(start, direction)
            for sign in (1,-1):
                nxt = min(points, key=lambda p:(sign*dot(p,direction),p))
                if dot(nxt,direction) != value:
                    break
            else:
                continue
            diff = [Q(a-b) for a,b in zip(nxt,start)]
            for pivot, row in basis.items():
                diff = [a-diff[pivot]*b for a,b in zip(diff,row)]
            assert diff[j]
            basis[j] = [a/diff[j] for a in diff]
            chosen.append(nxt)
            break
        else:
            break
    return tuple(sum(map(Q,col))/len(chosen) for col in zip(*chosen))


def face(oracle, table, key):
    """Return greatest winning support, forced ties and one full witness."""
    indices = [i for i,d in enumerate(table[key]) if d != inf]
    while indices:
        rivals = [v for v in sorted(table) if v != key and
                  all(table[v][i] != inf for i in indices)]
        ids = [key,*rivals]
        # LP columns 0..m are candidate scores. Add one nonnegative
        # variable per rival to account for achievable positive slack.
        # Margin vs earlier ID is strict. All positive counts or slacks
        # can simultaneously exceed one by addition and scaling.
        rows = [[table[v][i] for v in ids] for i in indices]
        unit = [0]*len(ids)
        for j in range(1,len(ids)):
            delta = unit.copy()
            delta[j] = -1
            rows.append(delta)
        kinds = [Kind(i) for i in range(len(rows))]
        lp = {t:(row,unit) for t,row in zip(kinds,rows)}
        constraints = [(0,j,v < key) for j,v in enumerate(rivals,1)]
        solved = oracle.solve(kinds, lp, constraints)
        if not solved:
            return None
        x = [z[0] for z in solved[:len(indices)]]
        support = [i for i,a in zip(indices,x) if a]
        if support != indices:
            indices = support
            continue
        ties = [key] + [v for v,(s,_) in zip(rivals,solved[len(indices):]) if not s]
        scale = 2*lcm(*(v.denominator for v in x))
        witness = [0]*len(table[key])
        for i,n in zip(indices,x):
            witness[i] = int(n*scale)
        return indices, ties, tuple(witness)
    return None


def compile_table(oracle, table):
    """Input maps ordered IDs to vectors of nonnegative integers or infinity."""
    if len({len(row) for row in table.values()}) > 1 or any(
        x != inf and (not isinstance(x,int) or x < 0)
        for row in table.values() for x in row
    ):
        raise ValueError('expected equal-width integer columns')
    signature, witnesses = {}, {}
    for key in sorted(table):
        cell = face(oracle,table,key)
        if cell is None:
            continue
        indices,ties,witness = cell
        points = {tuple(table[v][i] for i in indices) for v in ties}
        column = [inf]*len(table[key])
        for i,value in zip(indices,interior(points)):
            column[i] = value
        signature[key] = tuple(column)
        witnesses[key] = witness
    return signature,witnesses


def observe(table, counts):
    """Positive total required. Use exact arithmetic, including on long words."""
    entries = [(sum(d*n for d,n in zip(row,counts,strict=True) if n),v)
               for v,row in table.items()
               if all(d != inf or not n for d,n in zip(row,counts,strict=True))]
    return min(entries,default=None)
