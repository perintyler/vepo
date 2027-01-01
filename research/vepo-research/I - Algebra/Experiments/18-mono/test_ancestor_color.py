"""Bounded expanded comparisons, plus one unexpanded large witness."""
from collections import Counter
from itertools import combinations, combinations_with_replacement, product
from math import inf
import unittest

from ancestor_color import Kind, Oracle, World, distinguish, score


def replay(world,interface,witness):
    parents=world.parents.copy()
    colors=world.colors.copy()
    counter=1000  # greater than both maxima in these fixtures
    def add(links,color=0):
        nonlocal counter
        counter+=1
        parents[counter]=links
        colors[counter]=color
        return counter
    def extra(target,cost):
        for _ in range(cost):
            target=add((target,))
        return target
    rows,rival=witness
    if rival:
        common=add((),rival[1])
    word=[]
    for t,x,z in rows:
        for i in range(x):
            ends=[interface[t.i]]
            if t.j is not None:
                ends.append(extra(interface[t.j],t.fee+(z if i==0 else 0)))
            if rival:
                ends.append(extra(common,rival[0] if not word else 0))
            word.append(add(tuple(ends)))
    # Independent exact reachability by repeated edge relaxation.
    total={v:0 for v in parents}
    for w in word:
        costs={w:0}
        changed=True
        while changed:
            changed=False
            for v in list(costs):
                for u in parents[v]:
                    if costs.get(u,inf)>costs[v]+1:
                        costs[u]=costs[v]+1
                        changed=True
        total={v:x+costs[v] for v,x in total.items() if v in costs}
    if not total: return None
    return colors[min(total,key=lambda v:(total[v],v))]


def family(k,m):
    assert k>=2 and m>=3
    # rivals 0..k-1, special u=k, tips k+1..2k
    g={i:[] for i in range(2*k+1)}
    def route(sources,targets,length):
        # One entry edge per source followed by length-2 shared chain
        # edges and one edge to the selected target.
        sources,targets=list(sources),list(targets)
        assert sources and targets and set(sources)!=set(range(k))
        begin=len(g)
        for j in sources:
            g[k+1+j].append(begin)
        for t in range(begin,begin+length-2):
            g[t]=[t+1]
        g[begin+length-2]=targets
    for j in range(1,k):
        g[k+1+j].append(j-1)
    for bit in range((k-1).bit_length()):
        for value in [0,1]:
            sources=[j for j in range(k) if j>>bit&1==value]
            targets=[j for j in range(k) if j>>bit&1!=value]
            route(sources,targets,m)
    for parity in [0,1]:
        part=range(parity,k,2)
        route(part,range(k),m+1)
        route(part,[k],m)
    return World(g,dict.fromkeys(g,0)),list(range(k+1,2*k+1))


def controls():
    solver=Oracle(1000)
    def compare(a,b,I,expected=None):
        witness=distinguish(solver,a,b,I)
        if expected is not None:
            assert bool(witness)==expected,(a,b,I,witness)
        if witness is not None:
            assert replay(a,I,witness)!=replay(b,I,witness)
        return witness
    try:
        def fork(r,color):
            return World({0:(r,),2:(r,),r:()},{0:0,2:color,r:color})
        a,b=fork(-1,1),fork(1,1)
        print('monotone',compare(a,b,[0,2],True))
        compare(fork(-1,0),fork(1,0),[0,2],False)
        compare(a,b,[0],False)
        compare(a,World({0:(),2:()},{0:0,2:1}),[0,2],True)
        compare(a,World({0:(3,),3:(-1,),-1:(),2:(-1,)},{0:0,3:0,-1:1,2:1}),[0,2],True)
        compare(a,a,[0,2],False)
        # Force dropping one kind: competitor 1 ties exactly on row 0,
        # beats winner 0 on row 1. Competitor 2 missing on row 1 only.
        impossible={Kind(0):([1,1,0],[0]*3),Kind(1):([1,0,inf],[0]*3)}
        assert solver.cone(impossible,[0],[(0,1,False),(0,2,False)]) is None
        assert solver.work['prunes']
        print(dict(solver.work))
    finally:
        solver.close()

def comparisons():
    oracle=Oracle(940)
    stats=Counter()
    I=[1,2]
    # Authentic graph table directly in query-ancestor edges.
    kinds=[Kind(i) for i in range(2)]+[Kind(i,1-i,k) for i in range(2) for k in range(4)
                                       if i==0 or k]
    cases=[[(t,1,0) for t in word] for n in range(2,5)
           for word in combinations_with_replacement(kinds,n)]
    cases.extend([([(Kind(0),1,0),(Kind(1),1,0)],(k,c))
                  for k in range(6) for c in (0,1)])
    worlds=[]
    try:
        for a,b,c in product(range(2),repeat=3):
            world=World({0:(),1:(0,)*a,2:(0,)*b+(1,)*c},{0:1,1:0,2:1})
            reports=[replay(world,I,(x,None) if isinstance(x,list) else x) for x in cases]
            stats['appends_replayed']+=len(cases)
            worlds.append((world,reports))
        for (a,r),(b,s) in combinations(worlds,2):
            diff=distinguish(oracle,a,b,I)
            if diff:
                assert replay(a,I,diff)!=replay(b,I,diff)
                stats['positive']+=1
            else:
                assert r==s
                stats['equivalent']+=1
            stats['bounded_comparisons']+=len(r)
            stats['bounded_discriminations']+=r!=s
        print(dict(stats),dict(oracle.work))
    finally:
        oracle.close()


class TestColor(unittest.TestCase):
    def test_controls(self):
        controls()

    def test_small_worlds(self):
        comparisons()

    def test_unbounded_counts(self):
        w = World({0:(1,), 1:()}, {0:0, 1:1})
        self.assertEqual(score(w, [0,1], [(Kind(0),1,0), (Kind(1),10**400,0)]),
                         (1,1))
        k, m = 256, 32
        w, interface = family(k, m)
        counts = [1]
        for _ in range(k-1):
            counts.append(1 + (m-1)*counts[-1])
        total = sum(counts)
        self.assertEqual(total.bit_length(), 1264)
        rows = [(Kind(i), n, 0) for i, n in enumerate(reversed(counts))]
        for color in [0, 1]:
            world = World(w.parents, {**w.colors, k:color})
            self.assertEqual(score(world, interface, rows), (m*total, color))

    def test_invalid_inputs(self):
        for parents in [{0:(0,)}, {0:(1,)}]:
            with self.assertRaises(ValueError):
                World(parents, {0:1})
        w = World({0:()}, {0:1})
        with self.assertRaises(ValueError):
            distinguish(None, w, w, [1])


if __name__ == "__main__":
    unittest.main()
