"""Project all faces to an alphabet of at most k letters."""
from collections import Counter
from itertools import combinations_with_replacement
from math import gcd
from historycover_law_control import images,faces


def profile(w):
    c=Counter(w)
    g=gcd(*c.values())
    return tuple(sorted(t//g for t in c.values()))


def project(words,k,raw=False):
    return {profile(t) for w in words for v in ([w] if raw else faces(w))
            for t in images(v,range(k)) if len(set(t))>=2}


def run(where,build=False):
    for k in range(5):
        for d in range(2,6):
            small=[w for m in range(2,d+1) for w in combinations_with_replacement(range(3),m)]
            q=project(small,k)
            p=project([list(range(d))],k)
            assert (p<=q)==(min(k,d)<=3)
            assert bool(p)==(k>=2)
    print("20 caps, empty and singleton interfaces impose no obligations")
