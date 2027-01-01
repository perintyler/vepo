"""Future color equivalence with fresh labels ordered after all old labels."""
from collections import deque, Counter
from dataclasses import dataclass
from fractions import Fraction as Q
from graphlib import TopologicalSorter
from itertools import permutations
from math import inf, lcm
import re
import subprocess


@dataclass(frozen=True)
class Kind:
    """Interface indices and cost of a second entrance relative to the first.

    A tail allows additional cost on one copy of this row.
    """
    i: int
    j: int | None = None
    fee: int = 0
    tail: bool = False


@dataclass
class World:
    """Keep inputs immutable during comparison. Edges point to parents."""
    parents: dict[int, tuple[int, ...] | list[int]]
    colors: dict[int, int]

    def __post_init__(self):
        if self.parents.keys() != self.colors.keys() or any(
            not isinstance(v, int) or self.colors[v] not in (0, 1)
            or any(p not in self.parents for p in parents)
            for v, parents in self.parents.items()
        ):
            raise ValueError("expected binary colors and closed integer vertex set")
        TopologicalSorter(self.parents).prepare()  # raises CycleError on a cycle

    def distances(self, x):
        queue = deque([x])
        row = {x:0}
        while queue:
            v = queue.popleft()
            for p in self.parents[v]:
                if p not in row:
                    row[p] = row[v]+1
                    queue.append(p)
        return [row.get(y,inf) for y in sorted(self.parents)]


def combine(typ, matrix):
    a = matrix[typ.i]
    if typ.j is None:
        return a, [0]*len(a)
    b = matrix[typ.j]
    return ([min(x,typ.fee+y) for x,y in zip(a,b)],
            [int(typ.tail and x==inf and y<inf) for x,y in zip(a,b)])


def smtsum(terms):
    return '(+ 0 ' + ' '.join(terms) + ')'


class Oracle:
    """Persistent Z3 process for a bounded correctness investigation.

    The LP budget limits calls. No runtime bound for an individual solve.
    Always close this object. Any exception means no equivalence verdict.
    """
    def __init__(self, budget):
        if not __debug__:
            raise RuntimeError("solver consistency checks require assertions")
        self.work = Counter()
        self.budget = budget
        self.proc = subprocess.Popen(['z3','-in','-smt2'],stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE,text=True)

    def send(self, line):
        print(line,file=self.proc.stdin,flush=True)

    def close(self):
        try:
            self.send('(exit)')
        finally:
            self.proc.stdin.close()
            self.proc.stdout.close()
            status = self.proc.wait()
            if status:
                raise RuntimeError(f"Z3 exited with status {status}")

    def solve(self, kinds, table, constraints):
        # Count x, indicator b capped at one, aggregate tail excess z.
        # Compare only rivals reachable on every provisional row.
        if self.work['LP']>=self.budget:
            raise RuntimeError('LP budget reached')
        self.work['LP']+=1
        n=len(kinds)
        xs=['x%d'%i for i in range(n)]
        bs=['b%d'%i for i in range(n)]
        zs={i:'z%d'%i for i,t in enumerate(kinds) if t.tail}
        names=xs+bs+list(zs.values())
        lines=['(reset)','(set-logic QF_LRA)']
        for v in names:
            lines.extend([f'(declare-const {v} Real)',f'(assert (>= {v} 0))'])
        for x,b in zip(xs,bs):
            lines.append(f'(assert (and (<= {b} 1) (<= {b} {x})))')
        lines.append(f'(assert (>= {smtsum(xs)} 2))')
        for win,lose,strict in constraints:
            if any(table[t][0][lose]==inf for t in kinds):
                continue
            terms=[]
            for i,t in enumerate(kinds):
                d,s=table[t]
                for values,var in [(d,xs[i]),(s,zs.get(i))]:
                    k=values[lose]-values[win]
                    if k:
                        assert var
                        terms.append(f'(* {k} {var})' if k>=0 else f'(* (- {-k}) {var})')
            lines.append(f'(assert (>= {smtsum(terms)} {int(strict)}))')
        lines.extend([f'(maximize {smtsum(bs)})','(check-sat)'])
        self.send('\n'.join(lines))
        status=self.proc.stdout.readline().strip()
        if status=='unsat':
            return None
        if status!='sat':
            raise RuntimeError(status)
        self.send('(get-value ('+' '.join(names)+'))\n(echo "done")')
        buf=[]
        while True:
            line=self.proc.stdout.readline()
            if not line:
                raise RuntimeError('solver stopped')
            if line.strip()=='done':
                break
            buf.append(line)
        text=' '.join(' '.join(buf).split())
        values={}
        for key,value in re.findall(r'\(([xbz]\d+) (\(/ [\d.]+ [\d.]+\)|[\d.]+)\)',text):
            if value.startswith('(/'):
                a,b=value[2:-1].split()
                values[key]=Q(a)/Q(b)
            else:
                values[key]=Q(value)
        assert set(values)==set(names),text
        assert all(values[b] in (0,1) and bool(values[b])==bool(values[x])
                   for x,b in zip(xs,bs))
        return [(values[x],values.get(zs.get(i),Q(0))) for i,x in enumerate(xs)]

    def cone(self, table, required, constraints):
        """Find maximum support and restore integrality by common scaling."""
        kinds=[t for t,(d,s) in table.items() if all(d[k]!=inf for k in required)]
        while kinds:
            model=self.solve(kinds,table,constraints)
            if model is None:
                return None
            reduced=[t for t,(x,z) in zip(kinds,model) if x>0]
            if len(reduced)!=len(kinds):
                self.work['prunes']+=1
                # Dropped rows can make a previously absent rival reachable.
                kinds=reduced
                continue
            scale=lcm(*(v.denominator for pair in model for v in pair))
            solution=[(t,int(x*scale),int(z*scale)) for t,(x,z) in zip(kinds,model)]
            assert sum(x for _,x,_ in solution)>=2
            for a,b,strict in constraints:
                if any(table[t][0][b] == inf for t, _, _ in solution):
                    continue
                assert sum(x*(table[t][0][b]-table[t][0][a])+
                           z*(table[t][1][b]-table[t][1][a])
                           for t,x,z in solution)>=int(strict)
            return solution


def score(world, interface, rows):
    names=sorted(world.parents)
    matrix=[world.distances(i) for i in interface]
    scores=[0]*len(names)
    for t,x,z in rows:
        d,s=combine(t,matrix)
        scores = [inf if v == inf or a == inf else v + x*a + z*b
                  for v, a, b in zip(scores, d, s)]
    value,name=min(zip(scores,names))
    return (value,world.colors[name]) if value!=inf else (inf,None)


def distinguish(oracle, left, right, interface):
    """Return None for equivalence or (rows, probe) for a distinction.

    Each (kind, count, excess) describes count private new query sources
    attached by one edge to interface[kind.i]. For paired kinds attach
    also to interface[kind.j] via 1 + fee edges, adding all excess on one
    copy. If probe=(extra, color), attach every source to a shared new
    root of that color, one edge each plus extra edges for one source.
    Use disjoint private chains, fresh IDs above both old maxima, and issue
    one query containing all sources. See COLOR.md for assumptions and proof.
    """
    interface = tuple(interface)
    if len(set(interface)) != len(interface) or any(
        v not in left.parents or v not in right.parents for v in interface
    ):
        raise ValueError("expected distinct shared interface vertices")
    keys=sorted(left.parents)+sorted(right.parents)
    L=range(len(left.parents))
    R=range(len(left.parents),len(keys))
    matrix=[left.distances(i)+right.distances(i) for i in interface]
    simple=[Kind(i) for i in range(len(interface))]
    table={t:combine(t,matrix) for t in simple}
    # Phase 1. One old vertex cheaper than the entire opposite side.
    for one,other in [(L,R),(R,L)]:
        for v in one:
            rows=oracle.cone(table,[v],[(v,k,True) for k in other])
            if rows:
                low,high=sorted([score(x,interface,rows) for x in (left,right)])
                assert low[0]<high[0]
                return rows,(low[0],1-low[1])
    # Phase 2. Equal old minima, but distinct colors behind the tie rule.
    D=max((d for row in matrix for d in row if d<inf),default=0)
    for i,j in permutations(range(len(interface)),2):
        for fee in range(D+1):
            # At D=0 the two orientations can carry different excess fees.
            if fee==0 and D>0 and i>j:
                continue
            t=Kind(i,j,fee,fee==D)
            table[t]=combine(t,matrix)
    for u in L:
        for v in R:
            if left.colors[keys[u]]==right.colors[keys[v]]:
                continue
            tests=[(w,k,keys[k]<keys[w]) for w,side in [(u,L),(v,R)] for k in side if w!=k]
            rows=oracle.cone(table,[u,v],tests)
            if rows:
                a,b=[score(x,interface,rows) for x in (left,right)]
                assert a[0]==b[0] and a[1]!=b[1]
                return rows,None
    return None
