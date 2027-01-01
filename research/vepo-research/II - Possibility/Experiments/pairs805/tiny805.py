from pairs805 import project,count,combinations
from laws804 import trace,moves,laws,volume
from marginals803 import conditional
"""Exhaustive physical oracles for signed minima, multiplicity and recovery."""

from collections import Counter
from itertools import product
from math import comb
from random import Random
import unittest

from attached_rules import TRUE
from effect_spectrum import Budget
from factored_query import Slice
from factored_spectrum import Builder, Coefficients, FactoredSpectrum, Recipe
from repair_rules import valid
from spectrum_circuit import Edge, UNIT
from test_source_effects import exhaustive


class TestFactoredQuery(unittest.TestCase):
    def check(self,layer,weights,costs):
        w=Budget()
        dag=trace(layer,weights,w)
        active,rows=moves(layer.index,dag,w)
        ids,eqs=laws(rows,active,w)
        opt=min(costs.values())
        win=[x for x,c in costs.items() if c==opt]
        assert active in win
        assert dag[0]==(opt,len(win))
        assert set(ids)==set.union(set(),*(set(x^active) for x in win))
        derived=[{i:int(i in x)-int(i in active) for i in x^active} for x in win]
        assert laws(derived,active,w)==(ids,eqs)
        assert volume(ids,eqs,w)==sum(all(sum(co.get(i,0)*b for i,b in zip(ids,bits))==t for co,t in eqs) for bits in product([0,1],repeat=len(ids)))
        clauses=project(layer.index,dag,ids,w)
        expected=[(i,s,j,t) for i,j in combinations(ids,2) for s,t in product((0,1),repeat=2)
                  if not any((i in u)==s and (j in u)==t for u in win)]
        assert clauses==expected
        binary=combined=0
        for vals in product((0,1),repeat=len(ids)):
            b=dict(zip(ids,vals))
            if any(b[i]==s and b[j]==t for i,s,j,t in clauses):continue
            binary+=1
            combined+=all(sum(b[i]*c for i,c in co.items())==v for co,v in eqs)
        assert count(ids,eqs,clauses,w)==(binary,combined)
        assert combined>=len(win)

    def test_parity(self):
        data=[0,3,5,6]
        rows=[{i:1 for i in range(3) if a&(1<<i)} for a in data]
        w=Budget()
        ids,eqs=laws(rows,set(),w)
        for i,j in combinations(ids,2):
            assert len({(x.get(i,0),x.get(j,0)) for x in rows})==4
        assert count(ids,eqs,[],w)==(8,8)

    def test_adversary(self):
        for data in [[0,3,5,6],[0,2,3]]:
            rows=[{i:1 for i in range(3) if a&(1<<i)} for a in data]
            w=Budget()
            ids,eqs=laws(rows,set(),w)
            assert volume(ids,eqs,w)>len(data)
    def trial(self, args, grid):
        pairs = exhaustive(args, grid)
        expected = {(y, d) for y, d in pairs if not any(x == y and g < d for x, g in pairs)}
        index = FactoredSpectrum(*args, delay=8)
        self.assertEqual(index.counts, Counter(d for _, d in expected))
        m = len(args[-1])
        for d in index.counts:
            layer = Slice(index, d)
            edits = [y for y, g in expected if g == d]
            self.assertEqual(layer.frequency, tuple(sum(j in y for y in edits) for j in range(m)))
            for weights in ([u for _, _, u in args[-1]], [j % 7-3 for j in range(m)], [-1]*m, [0]*m):
                costs = {y: sum(weights[j] for j in y) for y in edits}
                self.check(layer,weights,costs)
                best = min(costs.values())
                result = layer.minimize(weights, Budget())
                self.assertEqual(result.cost, best)
                self.assertEqual(result.count, sum(c == best for c in costs.values()))
                self.assertEqual(costs[result.changes], best)
                opt,answers=conditional(layer,weights,Budget())
                self.assertEqual(opt,(best,result.count))
                for j,pair in enumerate(answers):
                    for bit,item in enumerate(pair):
                        vals=[v for y,v in costs.items() if (j in y)==bit]
                        self.assertEqual(item,(min(vals),vals.count(min(vals))) if vals else None)

    def test_exhaustive(self):
        rng = Random(718)
        keys = range(1, 5)
        grid = [dict(zip(keys, s)) for s in product((False, True), repeat=4)]

        def term():
            return rng.choice([*keys, -1, -2, -3, -4, TRUE, -TRUE])

        for _ in range(399):
            model = rng.choice(grid)
            base = {r for r in [(term(), term()) for i in keys] if valid(model, [r])}
            final = base | {(term(), term()) for i in range(rng.randrange(5))}
            chunks = [(rng.randrange(3), (term(), term()), rng.randrange(1, 4)) for j in range(8)]
            self.trial((model, base, final, {0: chunks[0][1]}, chunks), grid)
        for chunks in ([], [(0, (1, TRUE), 1)]):
            self.trial(({1: False}, set(), set(), {}, chunks), [{1: False}, {1: True}])
        base = {(-1, 2), (1, -2), (-3, 4), (3, -4)}
        chunks = [(0, (i,), 1) for i in (1, 1, -1, 3, -3)]
        self.trial((dict.fromkeys(keys, False), base, base, {}, chunks), grid)

    def test_powers(self):
        for step in (0, 3):
            recipe = Recipe(Budget())
            root = UNIT
            index = FactoredSpectrum({1: False}, set(), set(), {}, [])
            index.names = list(range(1, 9))
            index.size = 8
            index.signs = dict(enumerate(index.names))
            index.circuit = Coefficients(index.arithmetic)
            for i in index.names:
                branch = recipe.plus(recipe.label(UNIT, -i), recipe.label(UNIT, i).moved(step))
                root = recipe.times(root, branch)
            index.root = Builder(index).factor(recipe, root)
            index.counts = index.circuit.finish(Edge(index.root.gate, 0, 0))
            self.assertEqual(index.arithmetic["grouped"], 8)
            self.assertEqual(sum(index.counts.values()), 256)
            for d, n in index.counts.items():
                layer = Slice(index, d)
                self.assertEqual(layer.frequency, (n//2 if not step else n*(d//step)//8,)*8)
                weights = [-2, -1, -1, -1, 0, 0, 1, 2]
                result = layer.minimize(weights, Budget())
                k = d//step if step else 4
                self.assertEqual(result.cost, sum(weights[:k]))
                self.assertEqual(len(result.changes)*step, d)
                ties = comb(3, k-1) if 1 <= k <= 4 else 2 if k == 5 else 1
                self.assertEqual(result.count, ties if step else 4)
                self.assertEqual(layer.minimize([0]*8, Budget()).count, n)
                for coeff in [weights,[0]*8,[-1]*8,list(range(8))]:
                    opt,answers=conditional(layer,coeff,Budget())
                    pairs=[(s,sum(i*j for i,j in zip(s,coeff))) for s in product([0,1],repeat=8) if sum(s)*step==d]
                    self.check(layer,coeff,{frozenset(j for j,t in enumerate(s) if t):v for s,v in pairs})
                    for j,pair in enumerate(answers):
                        for bit,item in enumerate(pair):
                            vals=[v for s,v in pairs if s[j]==bit]
                            self.assertEqual(item,(min(vals),vals.count(min(vals))) if vals else None)

    def test_invalid(self):
        index = FactoredSpectrum({1: True}, set(), {(1,), (-1,)}, {}, [])
        self.assertFalse(index.counts)
        with self.assertRaises(ValueError):
            Slice(index, 0)
        layer = Slice(FactoredSpectrum({1: True}, set(), set(), {}, [(0, (1,), 1)]), 0)
        for bad in ([], [1, 2], [False], [1.5]):
            with self.assertRaises(ValueError):
                layer.minimize(bad, Budget())
        with self.assertRaises(OverflowError):
            layer.minimize([1 << 8192], Budget())


if __name__ == "__main__":
    unittest.main()

