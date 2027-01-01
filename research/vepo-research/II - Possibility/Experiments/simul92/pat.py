from lift import *
class Relative(Back):
    def relative(self,r,g,m,primary):
        blocked={r}
        q=[r]
        while q:
            u=q.pop()
            for v,t in g[u]:
                if not t and v not in blocked:
                    blocked.add(v);q.append(v)
        parents=[[] for _ in g]
        for u,edges in enumerate(g):
            if u in blocked:continue
            for v,t in edges:
                if v not in blocked:
                    parents[v].append((u,1 if not t else self.mk(abs(t),int(t<0),int(t>0))))
        E=[0]*len(g)
        self.pattern=[{} for _ in g]
        inv={0:1,1:0}
        def negate(a):
            if a not in inv:
                i,l,h=self.node[a]
                inv[a]=self.mk(i,negate(l),negate(h))
            return inv[a]
        for j,a in enumerate(primary):
            if a==1:continue
            seed=negate(a)
            col=[seed if x>>j&1 else 0 for x in m]
            q=deque(i for i,x in enumerate(col) if x)
            done=[0]*len(col)
            while q:
                u=q.popleft()
                if done[u]==col[u]:continue
                y=done[u]=col[u]
                assert u not in blocked
                E[u]|=1<<j
                for v,x in parents[u]:
                    self.visits+=1
                    if self.visits>8000000:raise OverflowError('edge budget')
                    if col[v]==seed:continue
                    val=self.op(col[v],self.op(y,x,False),True)
                    if val!=col[v]:
                        col[v]=val
                        q.append(v)
            for u,z in enumerate(col):
                if z:self.pattern[u][1<<j]=z
        return E

