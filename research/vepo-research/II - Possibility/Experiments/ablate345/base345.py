from router344 import *
def witness(D,R,rng=None):
    G={v:set()for v in D}
    for a,b in R:
        x,y=(a[0],b[0])if rng==None else (rng.choice(a),rng.choice(b))
        G[x].add(y)
    return G
def evaluate(D,R,L,w):
    sub={x:L[x]for x in D}
    H,blocks,bad=tie(witness(D,R),sub,w)
    Z,rows=partial(H,blocks,sub,bad,0,w)
    P=pack(Z,rows,sub,w)
    verifyroute(D,R,P,L)
    return cost(P,L)
