"""Repeated all-port tips contribute one saving per occurrence."""
from forkpareto_inputs_control import batch,observe
from forkladder_winner_control import scores
from forkslots_line_control import road


def run(where,build=False):
    ids=[2,4,6]
    for i in [1,3,7]:
        g=[(x,i) for x in ids]
        free=[x for x in range(9) if x not in ids+[i]]
        ((ok,ext,w,mx),)=batch(where,[(ids,g,9,i,6)])
        assert ok
        for u in [w,mx]:
            costs=scores(g+ext,u)
            assert costs[9]==costs[i]==2*len(u)
            assert all(c>=costs[i] for c in costs.values())
        for y in ids:
            x=next(x for x in ids if x!=y)
            alt=ext+road(ids,free,x,y,i)
            v=scores(alt,w)
            m,a,b=observe(alt,w)
            assert m==mx and a==(v[y],y) and b==(6+2,i)
            assert v[y]==v[i]-int(i<max(ids))
            erased=list(dict.fromkeys(w))
            assert observe(alt,erased)[1][1]==i
        print(i,len(w),"three crossings disappear after deduplicating raw")
