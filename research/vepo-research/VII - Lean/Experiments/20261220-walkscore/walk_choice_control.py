"""Replay Lean winner and ordered reduction equalities under repeated sources."""
from walk_local_control import distances
from walk_controls import execute


def bundle(es,w):
    return [(x,sorted(distances(es,x).items())) for x in dict.fromkeys(w)]


def report(es,w):
    d=dict((x,dict(ds)) for x,ds in bundle(es,w))
    v=[x for x in d if all(y==x or x not in d[y] for y in d)]
    def choose(word):
        if len(word)<2:
            return "none"
        common=set.intersection(*(set(d[x]) for x in word))
        if not common:
            return "none"
        n,c=min((sum(d[x][c] for x in word),c) for c in common)
        return f"some ({c},{n})"
    return f"some ({v},{choose(w)},{choose(v)})"


def prove(es,w,i):
    return f"""theorem result{i} : submit {es} {w} {bundle(es,w)} = {report(es,w)} := by
  decide +kernel
#print axioms result{i}
"""


def run(where,build=False):
    ring=[(x,(x+1)%5) for x in range(5)]
    diamond=[(3,0),(3,1),(2,0),(2,1)]
    cases=[(ring,[0,2]),(ring,[0,0,2]),(diamond,[3,2,3]),(diamond,[2,0,3]),
           ([],[]),([],[0]),([],[0,0]),([],[1,2])]
    assert report(ring,[0,2])=="some ([],some (2,2),none)"
    assert report(ring,[0,0,2])=="some ([],some (0,3),none)"
    assert report(diamond,[3,2,3])=="some ([3, 2],some (0,3),some (0,2))"
    lines="".join(prove(es,w,i) for i,(es,w) in enumerate(cases))
    for i,b in enumerate([[(1,[(1,0)])],[(0,[(0,0)]),(0,[])],
                          [(0,[(0,0),(1,1)]),(0,[(1,1),(0,0)])]]):
        lines+=f"theorem bad{i} : submit [(0,1)] [0,0] {b} = none := by decide +kernel\n"
        lines+=f"#print axioms bad{i}\n"
    result=execute(where,lines)
    assert len(result)==11 and all("does not depend on any axioms" in s for s in result),result
    print(len(result),"kernel checks, five-cycle flip and duplicate controls")
