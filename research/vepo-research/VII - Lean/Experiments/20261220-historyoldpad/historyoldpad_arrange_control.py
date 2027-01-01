"""Arbitrary old rows including nontransitive visible reach."""
from itertools import permutations
from historymany_schedule_control import extend
from historymutual_max_control import observe


def rows():
    edges=[(i,j) for i in range(3) for j in range(4) if i!=j]
    for mask in range(1<<len(edges)):
        h={i:{i:0} for i in range(3)}
        for bit,(i,j) in enumerate(edges):
            if mask>>bit&1:
                h[i][j]=1+((i+j)%3)
        yield h


def chain(h,w,d):
    top,_,a=observe(h,w)
    assert len(top)>=2
    fresh=list(range(100,100+d))
    links=list(zip(fresh,fresh[1:]+[top[0]]))
    g=extend(h,list(reversed(fresh)),links)
    v=fresh+list(dict.fromkeys(w))
    return v,g,top,a


def run(where,build=False):
    n=nontransitive=0
    for h in rows():
        if 1 in h[0] and 2 in h[1] and 2 not in h[0]:
            nontransitive+=1
        for w in permutations(h):
            if len(observe(h,w)[0])<2:
                continue
            for d in range(4):
                v,g,top,a=chain(h,w,d)
                assert len(set(v))==len(set(w))+d==len(g)
                n+=1
    assert n and nontransitive
    print(n,"assignments,",nontransitive,"rows with a nontransitive path")
