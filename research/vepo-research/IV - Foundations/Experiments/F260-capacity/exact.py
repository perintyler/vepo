from pathlib import Path
from graphlib import TopologicalSorter
count=0
def tick(n=1):
    global count
    assert count+n<=420000
    count+=n
def dp(n,L):
    start=[2+(L+2)*i for i in range(n*n)]
    active={x:i%2 for i,a in enumerate(start) for x in range(a,a+L)}
    dp={(0,0):0}
    for g in range(start[-1]+L+2):
        nxt={}
        for a,b in dp:
            for c in range(a,n+1):
                for d in range(b,2):
                    tick()
                    # In a selected gap the core and z have fixed relative order.
                    if g in active:
                        if active[g]==0 and ((b and a<n) or (d and c<n)):continue
                        if active[g]==1 and ((not b and a) or (not d and c)):continue
                    value=dp[a,b]+(sum(0<k<n for k in range(a,c+1)) if g in active else 0)
                    nxt[c,d]=max(nxt.get((c,d),0),value)
        dp=nxt
    assert dp[n,1]==2*L+n-2
    return dp[n,1]

src=(Path(__file__).resolve().parents[1]/'F259-scope/matrix.py').read_text()
exec(src[src.index('def build'):src.index('    def test(E')]+
     '    return core,z,nodes,arcs,h,starts,ends\n')

def cover(n,L):
    X,z,V,E,h,S,T=build(n,L)
    def lift(fixed,lo,hi):
        q={x:fixed.get(x,hi) for x in V}
        while True:
            tick()
            moved=False
            for x,y,l,r in E:
                if q[y]<=r and q[x]>max(l-1,q[y]):
                    q[x]=max(l-1,q[y])
                    moved=True
            if not moved:break
        assert min(q.values())>=lo and all(q[x]==v for x,v in fixed.items())
        # Check an actual order by independent comparison of action positions.
        dag=TopologicalSorter()
        for x,y,l,r in E:
            if q[x]==q[y] and l<=q[x]<=r:dag.add(y,x)
        for x in V:dag.add(x)
        w=sorted(dag.static_order(),key=q.get)
        for x,y,l,r in E:
            if w.index(y)<w.index(x):assert q[x]<l or q[y]>r
        return q
    for a in range(0,n*n,2):
        lo,hi=S[a],T[a+1]
        middle=T[a]+1
        for k in range(1,n):
            fixed={x:(lo if i<k else hi) for i,x in enumerate(X)}
            fixed[z]=middle
            # Include entire first and last selected gap as observations.
            lift(fixed,lo,hi)
        for g in [*range(S[a],T[a]+1),*range(S[a+1],T[a+1]+1)]:
            fixed={x:g for x in X}
            fixed[z]=middle
            lift(fixed,lo,hi)
    return (n*n//2)*min(2*L,n-1)
for n,L in [(2,2),(3,1),(3,2),(4,2),(6,3)]:
    print('max',n,L,dp(n,L))
for n in (2,4,6,8):
    for L in (1,n//2,n):
        print('cover',n,L,cover(n,L))
print('count',count)
