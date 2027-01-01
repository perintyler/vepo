from geodesic258 import *
S,A,L,R=inputs252()
w=Work()
V,D,H=paired(L,R,A,w,True)
g=Graph(D,H,True,None,w)
C=g.close(D,list(range(len(D))))
for i,(x,y,c,v)in enumerate(zip(L,R,C,V)):
    q=union(1<<v[j][0]for j in indices(c))
    t=union(1<<v[j][1]for j in indices(c))
    if x!=q or y!=t or not x&y:print(i,list(indices(x)),list(indices(y)),'bridge',[v[j]for j in indices(c)])
print(w)
