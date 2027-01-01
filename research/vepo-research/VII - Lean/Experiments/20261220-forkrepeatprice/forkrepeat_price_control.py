"""At fixed 2N distinct IDs the extra copies can be decisive."""
from forkrepeat_word_control import batch,observe
from forktoll_maxima_control import chain
from forkladder_winner_control import scores


def run(where,build=False):
    xs=[2,3,4]
    for i in [1,9]:
        g=[(x,i) for x in xs]+chain(2,4,5,4)
        (ok,ext,w,mx),smaller=batch(where,[(xs,g,10,i,h) for h in [5,4]])
        assert not ok and smaller[0]
        assert len(set(w))==len(set(smaller[2]))==6
        assert len(w)==(12 if i==1 else 9)
        vs=scores(g+ext,w)
        assert vs[4]==vs[i]-int(i==1)
        idx=2
        short=w[:idx]+w[idx+1:]
        assert set(short)==set(w)
        assert observe(g+ext,short)==(mx,(2*len(short),i),(6,i))
        print(i,len(w),"positions, removing one copy admits a five-edge crossing")
