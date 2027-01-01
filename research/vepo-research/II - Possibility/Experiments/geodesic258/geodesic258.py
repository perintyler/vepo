from rewrite257 import *
from shape252 import inputs252
def build(L,R,A,w):
    cap=sum(not x&y for x,y in zip(L,R))
    assert cap>0
    for Q in [L,R]:
        bound=bounds(envelope(Q,Q,A,w))
        assert not bound or bound[0][0]<=cap
    V,D,H=paired(L,R,A,w,True)
    G=Graph(D,H,True,None,w)
    assert G.root>=0
    return cap,V,G

def unit(i,x,y):return int(x!=y)
def shortest(model,A,X,Y,w,metric=unit):
    cap,V,g=model
    C=[[metric(i,x,a)+metric(i,a,b)+metric(i,b,y)for a,b in row]
       for i,(x,y,row)in enumerate(zip(X,Y,V))]
    w.charge('price',sum(map(len,C)))
    w.charge('tally',sum(len(ch)for i,ch in g.nodes))
    val=g.score(C)
    d,n=val[g.root]
    U,W=map(tuple,zip(*(v[j]for v,j in zip(V,g.get(C,val,0)))))
    before,after=route(X,U,A),route(W,Y,A)
    assert max(size(before),size(after))<=cap and hamming(U,W)==cap
    moves=[[(i,U[i])for i in block]for block in before]
    moves.append([(i,b)for i,(a,b)in enumerate(zip(U,W))if a!=b])
    moves.extend([[(i,Y[i])for i in block]for block in after])
    x=list(X)
    cost=0
    for block in moves:
        for i,y in block:cost+=metric(i,x[i],y);x[i]=y
    assert cost==d and tuple(x)==Y
    return d,n,moves

if __name__=='__main__':
    S,A,L,R=inputs252()
    w=Work()
    model=build(L,R,A,w)
    print('setup',model[0],w)
    donors,_=inputs(sys.argv[1:])
    paths,D,B,u,uses=generate([d for r,d in donors],w)
    assert make(D,B)==(S,A)
    X=[tuple(row.index(row[j])for row in D)for j in range(12)]
    xx,yy=ast.literal_eval((Path(__file__).parent.parent/'maximum249'/'main.log').read_text().splitlines()[-1].replace(') (','), ('))
    cases=[(i,j,X[i],X[j])for i,j in combinations(range(12),2)]
    cases.append((12,13,xx,yy))
    previous={}
    for line in (Path(__file__).parent.parent/'rewrite257'/'main.log').read_text().splitlines():
        if line.startswith(('route','cap')):continue
        i,j,h,s,b,e,*_=map(int,line.split())
        if b==5:previous[i,j]=h+e
    hist=Counter()
    for i,j,x,y in cases:
        direct=route(x,y,A)
        H=hamming(x,y)
        if inside(x,L)==inside(y,L):
            assert size(direct)<=5
            d,n,moves=H,0,[[(p,y[p])for p in block]for block in direct]
        else:
            assert inside(x,L)and inside(y,R)
            d,n,moves=shortest(model,A,x,y,w)
            if (i,j)in previous:assert previous[i,j]==d
        assert (d==H)==(size(direct)<=5)
        replay(x,y,B,5,moves,lambda z:valid(z,u,uses))
        if i!=12:hist[d-H]+=1
        print(i,j,H,size(direct),d-H,n,len(moves))
        print('route',i,j,json.dumps(moves))
    print('end',len(previous),hist,w)
