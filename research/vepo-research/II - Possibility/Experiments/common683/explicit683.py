from common683 import *
def tiny():
    rng=Random(683)
    V={1,2,3,4}
    grid=[dict(zip(sorted(V),b)) for b in product([False,True],repeat=4)]
    def literal():return rng.choice([*V,*(-i for i in V)])
    solved=loose=absent=0
    for j in range(160):
        x=rng.choice(grid)
        B={q for q in [(literal(),literal()) for i in range(3)] if valid(x,[q])}
        F=B|{(literal(),literal()) for i in range(3)}
        K=[(rng.randrange(2),(literal(),literal()),rng.randrange(1,5)) for i in range(6)]
        if j==0:
            x={t:False for t in V}
            B,F=set(),{(1,)}
            K=[('g',(1,),1),('a',(1,2),1),('b',(1,-2),1)]
        a=Pair(x,B,F,{},K)
        w=Work()
        n,first,G,facts,gap=analyze(a,w)
        if j==0:assert gap==0
        if gap:loose+=1;continue
        k,choose=book(V,G,w)
        base=[y for y in grid if valid(y,B) and labels(y,a.obs)==a.input]
        assert n==len(base)
        best=a.images()
        assert all(valid(y,G)==(direct(a,y)==best) for y in base)
        assert k==sum(valid(y,G) for y in base)
        if j==0:assert not k
        solved+=1
        absent+=not k
    print("tiny",solved,loose,absent)
def conditional():
    p,j,V,B,T,D,x,r=next(a for a in samples() if a[:2]==((16,0),5))
    K=[(p,(i,j),n) for p,t,i,j,n in dict(records())[p]]
    a=Pair(x,B,B|T,D,K)
    w=Work()
    n,choose,G,facts,gap=analyze(a,w)
    old=B|signed(a.obs,a.input)
    r,rows=simplify_units(sorted(old),w)
    s,other=simplify_units(sorted(G),w)
    active=set(map(abs,s-r))
    mixed=[q for q in rows if set(map(abs,q))&active and not set(map(abs,q))<=active]
    assert mixed==[(-1041,1905)]
    local={q for q in rows if set(map(abs,q))<=active}
    for i in [-1905,1905]:
        m,_=book(active,local|({(-1041,)} if i<0 else set()),w)
        k,_=book(V,G|{(i,)},w)
        t,_=book(V,old|{(i,)},w)
        assert k*m==t and k
        print('conditional',i,m,k)
if __name__=='__main__':tiny();conditional()
x={1:False,2:False}
a=Pair(x,set(),{(1,)},{},[('a',(1,2),1),('b',(1,-2),1)])
assert analyze(a,Work())[-1]>0
assert all(direct(a,y)!=a.images() for y in (x,toggle(x,{2})))
print("implicit witness also impossible")
