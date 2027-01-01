"""Compare the family used to force a long raw word with independent graph edits."""
from itertools import combinations
from forkexit_controls import execute
from forkdual_root_control import parse,distances,answer,outcome


def variants(ids,t,i,k):
    g=[(x,i) for x in ids]
    edits=[(f"graph {ids} {t} {i}",g)]
    edits.extend((f"ForkPool.dropEdge {ids} {i} {x}",[p for p in g if p[0]!=x]) for x in ids)
    edits.extend((f"ForkExit.both {ids} {t} {i} 0 {x} {y}",g+[(x,0),(y,0)])
                 for x,y in combinations(ids,2))
    return edits


def observe(g,word):
    seen=list(dict.fromkeys(word))
    ds={x:distances(g,x) for x in seen}
    top=[x for x in seen if all(x==y or x not in ds[y] for y in seen)]
    score=lambda w: answer(g,w) if len(w)>=2 else None
    return top,score(word),score(top)


def family(where,ids,t,i,k):
    edits=variants(ids,t,i,k)
    src=f"""#eval do
  let p := ForkDual.packet {ids} {t} {i} {k}
  IO.println p.rows
  IO.println p.inputs
"""
    for e,_ in edits:
        src+=f"  IO.println ({e})\n  IO.println (ForkDual.report ({e}) p)\n"
    lines=iter(execute(where,src))
    rows,raw=parse(next(lines)),parse(next(lines))
    ext=[(x,y) for x,ps in rows for y in ps]
    results=[]
    for j,(_,g) in enumerate(edits):
        assert parse(next(lines))==g
        mx,a,b=observe(g+ext,raw)
        assert mx==raw[len(ids):]
        assert next(lines)==f"(some ({mx}, ({outcome(a)}, {outcome(b)})))"
        assert (a[1]==i)==(j==0 or j>len(ids))
        assert (b[1]==i)==(j<=len(ids))
        results.append((g+ext,(mx,a,b)))
    assert not list(lines)
    print(len(edits),"worlds",raw,"survivors",mx)
    return raw,results


def run(where,build=False):
    for ids in [[2,3,4],[5,2,4,3]]:
        family(where,ids,6,1,3)
