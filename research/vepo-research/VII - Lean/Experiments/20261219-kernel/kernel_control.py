"""Independent signed-block and unit-DAG tests. Never expand the large examples."""
from itertools import combinations_with_replacement
from long_control import rows, full, winner


def block(n):
    # Different indexing from recursive doubling. A negative factor occurs
    # whenever a row bit is set and the corresponding column bit is clear.
    h=[[(-1)**((i & ~j).bit_count()) for j in range(n)] for i in range(n)]
    x=[n**i for i in range(n)]
    y=[sum(a*b for a,b in zip(row,x)) for row in h]
    assert min(y)>0 and sum(y)==n**n
    a=[row+[-int(j==i) for j in range(n)] for i,row in enumerate(h)]
    a+=[[-int(j==i+1) for j in range(n)]+[r[i] for r in h] for i in range(n-1)]
    return a,x+y


def graph(a,keep):
    d=len(a[0])
    m=len(a)
    g={x:[] for x in range(3*d+2*m+1)}
    for i in range(d):
        p=d+2*m+1+i
        path=[i,p,p+d]
        g[i].append(p)
        g[p].append(p+d)
        if keep:
            g[p].append(d)
        for j,r in enumerate(a):
            for k,t in enumerate((1,-1)):
                g[path[1+t*r[i]]].append(d+1+2*j+k)
    return g


def check(n):
    a,x=block(n)
    d=n+n
    volume=sum(x)
    assert volume==n**n+sum(n**i for i in range(n))
    g=graph(a,True)
    assert len(g)==5*d-1
    dist=rows(g)
    assert max(v for i in range(d) for v in dist[i].values())==3
    for j in range(d,d+1+2*len(a)):
        score=sum(dist[i][j]*v for i,v in enumerate(x))
        assert score==2*volume
    for i in range(d):
        # Adding a single operand must let at least one sink undercut the center.
        assert min(dist[i][j] for j in range(d+1,d+1+2*len(a)))==1
    print("n",n,"vertices",len(g),"arity",volume,"bits",volume.bit_length())


def small():
    a,x=block(2)
    d=4
    h,g=rows(graph(a,True)),rows(graph(a,False))
    w=tuple(i for i,v in enumerate(x) for _ in range(v))
    assert x==[1,2,3,1]
    assert winner(h,2*w)==winner(h,w)==d
    assert winner(h,w,priority=d+1)==d+1
    assert winner(g,w)==d+1
    tested=0
    for extension in (False,True):
        if extension:
            for r in (h,g):
                r[19]={19:0}
                for i in [0,1]:
                    for j,v in r[i].items():
                        r[19][j]=min(r[19].get(j,5),v+1)
        diffs=[]
        for n in range(2,8):
            for v in combinations_with_replacement([0,1,2,3]+[19]*extension,n):
                tested+=1
                if full(h,v)!=full(g,v):
                    assert n==7
                    diffs.append(v)
        assert w in diffs
        if not extension:
            assert diffs==[w]
    # A zero coordinate is possible for general equations. A homogeneous
    # solution on only one input loses to its diagonal.
    a=[[1,-1,0],[0,0,1]]
    z=rows(graph(a,True))
    assert winner(z,(0,1))==3
    assert winner(z,(0,1,2))!=3
    singleton=rows(graph([[1,0]],True))
    assert winner(singleton,(1,1))==1
    print("vectors",tested)


if __name__=="__main__":
    small()
    for n in (2,4,8,16,32):
        check(n)

