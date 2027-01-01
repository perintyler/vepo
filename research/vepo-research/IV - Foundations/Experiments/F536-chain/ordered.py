from fractions import Fraction as F
from itertools import combinations
def solve(down):
    m=len(down)
    order=sorted(range(m),key=lambda i: down[i].bit_count())
    down=[sum(1<<j for j,v in enumerate(order) if down[i]>>v&1) for i in order]
    assert all(x>>(i+1)==0 and x>>i&1 and all(down[j]&x==down[j] for j in range(i) if x>>j&1) for i,x in enumerate(down))
    c=[0]*m
    # Longest path in a natural topological order.
    def pack():
        end=[]
        path=[]
        for i,u in enumerate(down):
            t,C=max([(F(0),())]+[(end[j],path[j]) for j in range(i) if u>>j&1])
            end.append(t+F(1,c[i]+1))
            path.append(C+(i,))
        return max(zip(end,path)),[end[i]-F(1,c[i]+1) for i in range(m)]
    def width(r):
        partner={}
        def find(i,seen):
            for j in range(i):
                if r[i]>>j&1 and j not in seen:
                    seen.add(j)
                    if j not in partner or find(partner[j],seen):
                        partner[j]=i
                        return 1
            return 0
        return m-sum(find(i,set()) for i in range(m))
    w=width(down)
    best=None
    for k in range(401):
        (length,C),start=pack()
        if best is None or length*(k+w)<best[0]:
            best=length*(k+w),k,[x/length for x in start]
        for i in C:
            c[i]+=1
    cost,k,starts=best
    assert cost<m+1
    ans=[]
    for t in (1,3,5,7,9):
        layer=[int(t*x) for x in starts]
        ordered=[sum(1<<j for j in range(i) if down[i]>>j&1 and layer[j]<layer[i]) for i in range(m)]
        u=width(ordered)
        assert t*u<=m+t*w
        ans.append(u)
    print(m,w,k,float(cost),ans)
cases=[[(1<<(i+1))-1 for i in range(n)] for n in (4,8,12)]
cases.extend([[1,3,7,11,27,59],[1,2,7,15,31,3135,3199,3263,263,519,1024,2048],
              [1,2,4,9,18,36,91,182,511]])
units=sum(401*len(c)**2+6*len(c)**3 for c in cases)
assert units<350000
for c in cases:solve(c)
print('units',units)
