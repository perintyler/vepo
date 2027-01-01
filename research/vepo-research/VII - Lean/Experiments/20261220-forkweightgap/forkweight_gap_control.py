"""Insert a shortcut to an omitted port and mask a pair rival."""
from forkweight_tips_control import packet,observe,distances
from forktoll_maxima_control import chain
from forkladder_winner_control import scores


def run(where,build=False):
    for xs in [[2,3,4],[2,3,4,5]]:
        ext,w,_=packet(where,xs,1,5)
        g=ext+[(x,1) for x in xs]
        pair=[(xs[0],0),(xs[-1],0)]
        mx=observe(g,w)[0]
        assert observe(g,w)!=observe(g+pair,w)
        for a,x in zip(mx,xs,strict=True):
            d=distances(g,a)
            assert d[x]+1>=d[1]+len(xs)
            bad=g+chain(a,x,100,len(xs)-1)
            assert scores(bad,mx)[x]==scores(bad,mx)[1]-1
            assert observe(bad,w)==observe(bad+pair,w)
            at=g+chain(a,x,100,len(xs))
            assert scores(at,mx)[x]==scores(at,mx)[1]
            assert observe(at,w)!=observe(at+pair,w)
        print(len(mx),"one-step failures and equality cases")
