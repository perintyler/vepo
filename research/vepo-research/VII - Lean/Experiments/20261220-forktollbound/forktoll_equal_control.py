"""Try to attain the lower bound with a long shared branch and short fallback paths."""
from itertools import permutations,combinations
from forktoll_maxima_control import chain,observe,verify
from forkexit_minimum_control import nearest


def ladder(ids,t,m):
    n=len(ids)
    assert n<=m and max(ids)<t
    mid=[t+2+2*r for r in range(n)]
    edges=[]
    for x,a in zip(ids,mid):
        edges.extend([(a,x),(a,a-1),(a-1,t)])
        edges.extend((a-1,y) for y in ids if x!=y)
    stop=mid[-1]+1
    edges.extend((stop,a) for a in mid)
    head=stop+m
    edges.extend((a,a-1) for a in range(stop+1,head+1))
    top=[head+2+2*r for r in range(m)]
    for r,a in enumerate(top):
        edges.extend([(a,a-1),(a-1,t),(a-1,head)])
        edges.extend((a,x) for j,x in enumerate(ids) if j!=r)
    assert all(x>y for x,y in edges)
    return mid+top,edges


def run(where,build=False):
    ids=[2,3,4]
    samples=[]
    n=0
    for i in [1,5]:
        g=[(x,i) for x in ids]
        for h in [4,5,6]:
            m=h-(i==5)
            w,ext=ladder(ids,12,m)
            mx,a,b=observe(g+ext,w)
            assert mx==w[3:] and a==(2*len(w),i) and b==(2*m,i)
            for x,y in permutations(ids,2):
                alt=g+ext+chain(x,y,6,h-1)
                cut,c,d=observe(alt,w)
                assert cut==mx and c==(2*len(w)-int(i<y),y) and b==d
                assert sum(y not in nearest(g+ext,u,ids) for u in w)==len(ids)
                shorter,e=ladder(ids,12,m-1) if m>3 else (None,None)
                if shorter:
                    assert observe(g+e,shorter)==observe(g+e+chain(x,y,6,h-1),shorter)
                n+=1
                if h==4 and x==2 and y==3:
                    samples.extend([(g+ext,w),(alt,w)])
            for x,y in combinations(ids,2):
                assert observe(g+ext+[(x,0),(y,0)],w)[2][1]==0
            for x in ids:
                assert observe([p for p in g if p[0]!=x]+ext,w)[1][1]!=i
    verify(where,samples)
    print(n,"long crossings attain equality with only the raw comparison changing")
