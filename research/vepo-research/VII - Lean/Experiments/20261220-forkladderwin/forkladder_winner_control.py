"""Challenge every competitor, including fresh vertices common to all upper inputs."""
from forkladder_shape_control import batch
from range_sheet_control import distances


def scores(g,w):
    d=[distances(g,x) for x in w]
    return {c:sum(a[c] for a in d) for c in set.intersection(*(set(a) for a in d))}


def run(where,build=False):
    xs=[2,3,4]
    t=6
    cases=[(xs,[(x,i) for x in xs],t,i,h) for i in [1,5] for h in [3,5]]
    for (_,full,raw,(mx,f,b)),(_,_,_,i,h) in zip(batch(where,cases),cases,strict=True):
        for w in [raw,mx]:
            values=scores(full,w)
            assert values[i]==values[t]==2*len(w)
            assert all(values[y]>values[i] for y in xs)
            assert all(cost>=values[i] for y,cost in values.items() if y>=t)
        # The first shared chain vertex is an additional fresh tie on the maximal word.
        assert scores(full,mx)[t+3+5*len(mx)]==2*len(mx)
        assert f==(2*len(raw),i) and b==(2*len(mx),i)
    print("4 complete candidate tables and 4 fresh ties beyond the root")
