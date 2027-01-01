from split333 import *
def scenarios(C,b):
    for A,B in sides(C,b<0):
        if b>=0 and 1425 in B:
            B={1425} if b else B-{1425}
        if B:yield A,B
def fixed(p,q,b):
    if b<0:return q[::-1]
    rows=[]
    for D in p:
        if 1425 in D:
            H={1550,1426} if b else {1587}
        elif 2022 in D:H={2022}
        else:H=set()
        assert H<=D
        rows.extend(r for r in (D-H,H)if r)
    return rows
def check(P,V,L,rules):
    t={x:j for j,r in enumerate(P)for x in r}
    assert len(t)==sum(map(len,P)) and t.keys()==V
    assert all(r and files(r,L)<=8 for r in P)
    return [(A,B)for A,B in rules if max(t[i]for i in A)<max(t[i]for i in B)]
if __name__=='__main__':
    _,_,_,V,C,L=data()
    p,q=plans(V,C,L)
    for b in (0,1,-1):
        P=fixed(p,q,b)
        bad=check(P,V,L,scenarios(C,b))
        print(b,len(P),len(bad),bad[:8])
