from bytes824 import byprice
from strip821 import stripped,compile_graph
from mates819 import *
from free818 import trial
from itertools import product
from attached_rules import TRUE
from test_source_effects import exhaustive
from repair_rules import valid
from random import Random
import unittest

class Tiny(unittest.TestCase):
    def trial(self,args,grid):
        ex=exhaustive(args,grid)
        expected={(y,d) for y,d in ex if not any(z==y and k<d for z,k in ex)}
        ids=set(range(len(args[-1])))
        z=FactoredSpectrum(*args,delay=8)
        if not expected:
            assert not z.counts
            return
        by=full(z,Budget())
        for i in z.counts:
            vals=[len(y) for y,d in expected if d==i]
            assert by[i]==(min(vals),vals.count(min(vals)))
        r=trial(z,Budget())
        winners={y for y,d in expected if d-len(y)==r['M']}
        assert len(winners)==r['mass']
        flip={j for j in ids if all(y^{j} in winners for y in winners)}
        assert set(r['low'])<=flip<=set(r['upper'])
        graph=compile_graph(z,Budget())
        for free in [flip,set(r['low'])]:
            assert stripped(z,graph,free,Budget())==face(z,Budget())[1]
        for d in z.counts:
            group=[y for y,g in expected if g==d and y in winners]
            for weights in [[b for p,q,b in args[-1]],[i%5-2 for i in ids],[0]*len(ids)]:
                a=byprice(z,graph,flip,d,weights,Budget())
                if not group:
                    assert a is None
                    continue
                values={y:sum(weights[i] for i in y) for y in group}
                assert values[a.changes]==a.cost==min(values.values())
                assert a.count==list(values.values()).count(a.cost)
        score,N,pairs=solve(Direct(*args,delay=8),Budget())
        assert score==r['M'] and N==len(winners)
        for i in ids:assert pairs.get(i,0)==sum((y^{i} in winners) for y in winners)
        for a,b in [(1,1),(1,2),(0,1),(-1,1)]:
            top=max(a*d-b*len(y) for y,d in expected)
            counts=Counter(d for y,d in expected if a*d-b*len(y)==top)
            assert face(z,Budget(),a,b)==(top,counts)

    def test_corr(self):
        f={frozenset(),frozenset([1,2])}
        assert sum(1 in a for a in f)==1 and all(a^{1} not in f for a in f)
        z=FactoredSpectrum({1:False,2:False},{(1,-2),(-1,2)},{(1,-2),(-1,2)},{},[(0,(1,),1),(0,(2,),1)])
        assert not trial(z,Budget())['upper']
    def test_complement(self):
        from factored_spectrum import Builder,Recipe
        from spectrum_circuit import UNIT
        z=FactoredSpectrum({1:False},set(),set(),{},[])
        z.names=[1];z.signs={0:-1};z.size=1
        raw=Recipe(Budget())
        root=raw.plus(raw.label(UNIT,1),raw.label(UNIT,-1).moved(1))
        z.root=Builder(z).factor(raw,root)
        graph=compile_graph(z,Budget())
        assert graph[0]==0
        assert stripped(z,graph,{0},Budget())=={0:1,1:1}
        for d in [0,1]:
            assert byprice(z,graph,{0},d,[9],Budget()).cost==9*d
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


    def test_steps(self):
        for k in [1,3]:
            V=range(1,k+1)
            edges={(1,-i) for i in V}|{(-1,i) for i in V}
            grid=[dict(zip(V,x)) for x in product([True,False],repeat=k)]
            args=(dict.fromkeys(V,False),edges,edges,{},[(0,(1,),1)])
            self.trial(args,grid)
            assert full(FactoredSpectrum(*args),Budget())[k]==(1,1)
if __name__=='__main__':unittest.main()
