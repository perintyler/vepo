"""Delete each distinct rectangular support to test necessity independently."""
from itertools import product
from profile_control import subs

def cover(points,tests):
    return len({tuple(x in t for t in tests) for x in points})==len(points)

def required(points,tests):
    assert cover(points,tests)
    return {t for t in tests if not cover(points,tests-{t})}

def systems():
    for points in subs(range(4)):
        if points:
            tests={points}|{frozenset(x for x in points if x>>i&1) for i in range(2)}
            f=required(points,tests)
            yield points,tests,f,cover(points,f),bool(points.difference(*(tests-{points})))

def rect(x,y):
    return frozenset(product(x,y))

if __name__=="__main__":
    lost=checked=good=0
    for (x,t,f,a,p),(y,u,g,b,q) in product(systems(),repeat=2):
        both=rect(x,y)
        family={rect(s,v) for s in t for v in u}
        observed=required(both,family)
        assert observed==({rect(s,y) for s in f if q}|{rect(x,v) for v in g if p})
        least=cover(both,observed)
        assert least==((len(x)==1 or (a and q)) and (len(y)==1 or (b and p)))
        lost+=a and b and not least
        checked+=1
        good+=least
        if x=={0,1} and y=={1,2,3}:
            assert a and b and not least and len(observed)==2
            print("two by three",len(f),len(g),len(observed))
    assert lost
    print("pairs",checked,"least",good,"lost",lost)
