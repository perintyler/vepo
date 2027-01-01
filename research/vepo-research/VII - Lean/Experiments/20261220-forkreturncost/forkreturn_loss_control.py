"""All internal vertices lose to i, even the earliest by rank."""
from itertools import permutations
from forkreturn_cut_control import loop,batch,observe
from forkladder_winner_control import scores


def run(where,build=False):
    xs=[2,4,6]
    star=[(x,3) for x in xs]
    ((ok,ext,w,mx),)=batch(where,[(xs,star,8,3,6)])
    assert ok
    tested=0
    for order in permutations([0,1,5,7]):
        for y in xs:
            g=loop(xs,3,list(order),y)+ext
            m,a,b=observe(g,w)
            assert m==mx and b==(6,3) and a==(2*len(w)-int(3<y),y)
            for u in [w,mx,w+[w[0]],mx*2]:
                old=scores(star+ext,u)
                new=scores(g,u)
                for z,v in old.items():
                    if z!=y:
                        assert new[z]==v
                for j,z in enumerate(order,1):
                    assert new[z]==new[3]+j*len(u)
                    tested+=1
    print(tested,"strict losses to the common target")
