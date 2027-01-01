from hidden809 import *
from attached_rules import TRUE
from test_source_effects import exhaustive
from repair_rules import valid
from random import Random
import unittest

class Tiny(unittest.TestCase):
    def trial(self,args,grid):
        ex=exhaustive(args,grid)
        expected={(y,d) for y,d in ex if not any(z==y and k<d for z,k in ex)}
        try:obj=local(args,set(),set(range(len(args[-1]))),[],Budget())
        except Infeasible:
            assert not expected
            return
        for bits in product([0,1],repeat=len(args[-1])):
            u=frozenset(j for j,b in enumerate(bits) if b)
            assert evaluate(obj,u)==dict(expected).get(u,INF)
        if expected:
            active,d=min(expected,key=lambda p:(p[1],sorted(p[0])))
            ixs={i for i in range(len(args[-1])) if i%2}
            obj=local(args,active,ixs,[],Budget())
            for y,g in expected:
                assert evaluate(obj,y)==(g if not (y^active)-ixs else INF)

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
            assert evaluate(local(args,set(),{0},[],Budget()),{0})==k
if __name__=='__main__':unittest.main()
