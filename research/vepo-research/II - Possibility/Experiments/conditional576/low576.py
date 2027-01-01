from upper576 import *
def linked(groups):
    # bags of conditions and payers linked only through payers
    bags=[]
    for D,P in groups:
        A,B=[],[]
        for L,H,F in bags:
            (A if F&set(P) else B).append((L,H,F))
        B.append(([(D,P)]+[item for L,H,F in A for item in L],D.union(*(H for L,H,F in A)),set(P).union(*(F for L,H,F in A))))
        bags=B
    return bags

def learn(p,C,J,x,y,u,v,U):
    T,W,base=price(p)
    w=Work()
    q,l,ways,paid=refine(C,T,W,w)
    assert l+base==u
    print('initial',len(q),dict(w))
    Q=[(frozenset(),tuple(P)) for P in q]
    w=Work()
    n=len(T)
    A=T+[soft(*p.chunks[j][2:4],True) for j in J]
    bad=[]
    checked=0
    for H,tab in U:
        for D in sorted(tab,key=lambda z:(len(z),sorted(z))):
            target=u+tab[D][0]-base
            demand={n+J.index(j) for j in D}
            while True:
                v0,k,z=hit([P for B,P in Q if B<=D],W,w)
                assert v0<=target
                if v0==target:
                    checked+=1
                    break
                keep=(set(range(n))-set(z))|demand
                def cause(I,both):
                    if not both:return conflict(C,A,sorted(I),w)
                    pos=conflict(C+[(1627,)],A,sorted(I),w)
                    if pos is None:return None
                    neg=conflict(C+[(-1627,)],A,sorted(I),w)
                    if neg is not None:return pos|neg
                both=False
                S=cause(keep,both)
                if S is None:
                    both=True
                    S=cause(keep,both)
                if S is None:
                    bad.append((sorted(D),(target-v0)/p.a.total,k))
                    break
                for i in sorted(S):
                    if i in S:
                        h=cause(S-{i},both)
                        if h is not None:S=h
                B=frozenset(J[i-n] for i in S if i>=n)
                P=tuple(sorted(i for i in S if i<n))
                assert P and B<=D and not set(z)&set(P)
                for extra in ([[(1627,)],[(-1627,)]] if both else [[]]):
                    assert simplify_units(C+extra+[c for i in S for c in A[i]],w) is None
                Q.append((B,P))
                print('learn',sorted(B),P,both,w['reason'])
    print('failed',len(bad),bad[:6],'success',checked,dict(w))
    bags=linked(Q)
    print('components',len(bags),[(len(L),sorted(H),len(F)) for L,H,F in bags if H])
    print('json',json.dumps([(sorted(B),P) for B,P in Q]))
    return Q,bad
def main():
    args=endpoints()
    U=upper(*args)
    learn(*args,U)
if __name__=='__main__':main()
