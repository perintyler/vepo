from scale822 import *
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
        for mode in ('syntax','merge','scale'):
            assert direct(z,Budget(),mode)==face(z,Budget())
        for a,b in [(1,1),(1,2),(0,1),(-1,1)]:
            top=max(a*d-b*len(y) for y,d in expected)
            counts=Counter(d for y,d in expected if a*d-b*len(y)==top)
            assert face(z,Budget(),a,b)==(top,counts)

    def test_scaling(self):
        for mode in ('syntax','merge','scale'):
            w=Budget()
            pool=Pool(w,mode)
            a,b=Row(0,0,1),Row(0,1,1)
            assert pool.actual(pool.plus(a,b))=={0:1,1:1}
            assert pool.actual(pool.plus(a,a))=={0:2}
            x=pool.save({0:2,2:4})
            y=pool.save({0:4,2:2})
            z=pool.plus(x,y)
            assert pool.actual(z)=={0:6,2:6}
            assert pool.get(pool.product(z,z),2)==72
            assert pool.actual(pool.plus(x.moved(1),y))=={0:4,1:2,2:2,3:4}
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
