from bytes824 import byprice
from width825 import Slice
from chord829 import solve,Direct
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
        ids=set(range(len(args[-1])))
        z=FactoredSpectrum(*args,delay=8)
        if not expected:
            assert not z.counts
            return
        for b in [[v for p,t,v in args[-1]],[j%5-2 for j in ids]]:
            for d in z.counts:
                q=Direct(*args,delay=8)
                bills={y:(len(y),sum(b[j] for j in y)) for y,g in expected if g==d}
                front=sorted({(k,c) for k,c in bills.values() if not any(l<=k and t<=c and (l,t)!=(k,c) for l,t in bills.values())})
                clip=(front[-1][0]-front[0][0],front[0][1]-front[-1][1])
                for limit in [clip]:
                    def end(pair):
                        ys=[y for y,v in bills.items() if v==pair]
                        return (*pair,len(ys),ys[0])
                    a=solve(q,d,b,Budget(),end(front[0]),end(front[-1]))
                    assert [(k,v) for k,v,n,y in a]==front
                    for k,v,n,y in a:
                        assert bills[y]==(k,v) and n==list(bills.values()).count((k,v))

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

