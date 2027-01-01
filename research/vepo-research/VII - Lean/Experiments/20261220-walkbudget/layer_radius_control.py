"""Check the worst eccentricity per pair of supports against all three-node graphs."""
from ast import literal_eval
from itertools import product
from walk_layer_controls import execute
from suite_batch_control import subsets


def simple(g,x):
    d={}
    def visit(v,seen):
        d[v]=min(d.get(v,len(seen)),len(seen))
        for a,b in g:
            if a==v and b!=v and b not in seen:
                visit(b,seen|{v})
    visit(x,set())
    return d


def run(where,build=False):
    best={}
    slack=0
    for es in subsets(list(product(range(3),repeat=2))):
        for x in range(3):
            key=frozenset(a for a,b in es),frozenset(b for a,b in es),x
            n=max(simple(es,x).values())
            if key not in best or best[key][0]<n:
                best[key]=(n,es)
    src="""def testStretch (es : Edges) (x : Nat) :=
  (radius es x, stretch es x)
"""
    for (_,_,x),(_,es) in best.items():
        src+=f"#eval IO.println (testStretch {es} {x})\n"
    for ((s,t,x),(n,g)),line in zip(best.items(),execute(where,src),strict=True):
        k,gs=literal_eval(line)
        assert n==k
        if x in s:
            assert {a for a,b in gs}==s and {b for a,b in gs}==t
            assert max(simple(gs,x).values())==k
    for es in subsets(list(product(range(3),repeat=2))):
        for x in range(3):
            key=frozenset(a for a,b in es),frozenset(b for a,b in es),x
            slack+=max(simple(es,x).values())<best[key][0]
    assert slack>0 and simple([(0,1),(1,2)],0)[2]==2
    print(len(best),"support and source groups,",slack,"non-tight individual cases")
