"""Check every fee and one-occurrence deletion on longest crossings."""
from itertools import permutations
from forkweight_tips_control import packet,observe,distances,nearest
from forkslots_line_control import road
from forkladder_winner_control import scores


def run(where,build=False):
    xs=[2,4,6]
    c=5
    n=len(xs)
    for i in [1,3,5,7]:
        ext,w,lower=packet(where,xs,i,c)
        mx=w[-n:]
        free=[a for a in range(c+n) if a not in xs+[i]]
        star=ext+[(x,i) for x in xs]
        for x,y in permutations(xs,2):
            g=ext+road(xs,free,x,y,i)
            fees=[]
            for a in w:
                fee=0 if y in nearest(ext,a,xs) else n if a in mx else 1
                fees.append(fee)
                old,new=distances(star,a),distances(g,a)
                assert new[y]+1>=old[i]+fee+(c-n)*(new[y]<old[y])
            assert sum(fees)+c-n+int(y>i)<=len(w)
            assert sum(fees)+c-n+int(y>i)==len(w)-(y<i and i<max(xs))
            at=xs.index(y)
            short=w[:at]+w[at+1:]
            assert observe(g,w)[1][1]==y
            assert (observe(g,short)[1][1]==i)==(y>i or i>max(xs))
            assert scores(g,mx)[y]>scores(g,mx)[i]
        print(i,len(w),lower,"six longest crossings and six one-copy deletions")
