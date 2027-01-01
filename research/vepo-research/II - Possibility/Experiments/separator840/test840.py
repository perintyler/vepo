from bytes824 import byprice
from width825 import Slice
from separator840 import run
from collections import Counter
from strip821 import stripped,compile_graph
from mates819 import FactoredSpectrum,Budget,full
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
        counts,front=run(args,{})
        assert counts==Counter(d for y,d in expected)
        b=[v for p,t,v in args[-1]]
        for d,rows in front.items():
            scores=Counter((len(y),sum(b[i] for i in y)) for y,g in expected if g==d)
            assert rows==sorted((k,v,n) for (k,v),n in scores.items() if not any(
                j<=k and t<=v and (k,v)!=(j,t) for j,t in scores))

    def test_hidden(self):
        f=FactoredSpectrum({1:False,2:False},{(-2,1)},set(),{},[(1,(1,),2)])
        assert f.counts=={0:1,1:1}
        a=FactoredSpectrum({1:False,2:False},{(-2,1)},{(2,)},{},[(1,(1,),2)])
        assert a.counts=={1:1,2:1}

    def test_sharp(self):
        for m in range(2,17):
            bills=[[1]*i+[m*m+m+1-i*i-i] for i in range(m+1)]
            assert min(map(min,bills))>=1
            front=[(len(y),sum(y)) for y in bills]
            assert all(k<h and b>c for (k,b),(h,c) in zip(front,front[1:]))
            assert all(m*b>(m-i)*front[0][1]+i*front[-1][1] for i,(k,b) in enumerate(front) if 0<i<m)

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

