from masks344 import *
def splice(D,R,L,T,masks,w):
    live=set(D);arms=[[],[]]
    rows=[(set(a),set(b))for a,b in R]
    active=(1<<len(T))-1
    while files(live,L)>8:
        ban=[0,0]
        for a,b in rows:
            ban[0]|=block(a,b,masks)
            ban[1]|=block(b,a,masks)
        w.charge('block',sum(len(a)+len(b)for a,b in rows))
        while True:
            choices=active&~(ban[0]&ban[1])
            if not choices:raise ValueError("incomplete menu")
            bit=choices&-choices
            active^=bit
            step=T[bit.bit_length()-1]&live
            if step:break
        side=int(bool(ban[0]&bit))
        arms[side].append(step)
        updated=[]
        for a,b in rows:
            left,right=(b,a)if side else (a,b)
            if right&step:continue
            left-=step
            assert left
            updated.append((a,b))
        rows=updated
        live-=step
    return arms[0]+([live]if live else [])+arms[1][::-1]
def verifyroute(D,R,P,L):
    t={v:i for i,row in enumerate(P)for v in row}
    assert t.keys()==D and sum(map(len,P))==len(D)
    assert all(0<files(r,L)<=8 for r in P)
    assert all(max(t[a]for a in A)>=min(t[b]for b in B)for A,B in R)
def reorder(D,R,P,L,w):
    t={v:i for i,row in enumerate(P)for v in row}
    G={i:set()for i in D}
    for A,B in R:
        a=max(A,key=t.get)
        b=min(B,key=t.get)
        G[a].add(b)
    sub={v:L[v]for v in D}
    H,blocks,bad=tie(G,sub,w)
    Z,rows=partial(H,blocks,sub,bad,0,w)
    return pack(Z,rows,sub,w)
def scc(D,R,L,w):
    G={v:set()for v in D}
    for A,B in R:G[A[0]].add(B[0])
    z=condense(G,{i:{i}for i in G},L,w)
    if z:return pack(*z,L,w)
def compare(X,Y,C,L,T,masks,w):
    D,R=project(X,Y,C,w)
    P=splice(D,R,L,T,masks,w)
    Q=reorder(D,R,P,L,w)
    B=scc(D,R,L,w)
    seq=[sequential(P,L),Q,B]
    for row in seq:
        if row!=None:verifyroute(D,R,row,L)
    return seq
