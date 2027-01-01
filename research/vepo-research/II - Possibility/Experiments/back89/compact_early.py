from back import *
class Compact(Back):
    def __init__(self,n):
        super().__init__(n)
        self.steps=Counter()
    def compact(self,columns,parents):
        before=len(self.apply)
        self.steps['apps']+=before
        self.steps['nodes']+=len(self.node)
        self.steps['max_app']=max(self.steps['max_app'],before)
        self.steps['max_nodes']=max(self.steps['max_nodes'],len(self.node))
        assert self.steps['apps']<=20000000
        old=self.node
        self.node=old[:2]
        self.unique={}
        self.apply={}
        self.memo={}
        ids={0:0,1:1}
        def copy(u):
            self.steps['copies']+=1
            assert self.steps['copies']<=20000000
            if u not in ids:
                i,l,h=old[u]
                ids[u]=self.mk(i,copy(l),copy(h))
            return ids[u]
        for col in columns:
            col[:]=[copy(a) for a in col]
        for row in parents:row[:]=[(v,copy(x)) for v,x in row]
        self.steps['live']=max(self.steps['live'],len(self.node))
    def backward(self,graph,masks):
        assert len(graph)*self.n<=500000
        parents=[[] for _ in graph]
        for u,edges in enumerate(graph):
            for v,t in edges:
                parents[v].append((u,1 if not t else self.mk(abs(t),int(t<0),int(t>0))))
        columns=[]
        for i in range(self.n):
            col=[(x>>i)&1 for x in masks]
            urgent=deque(u for u,a in enumerate(col) if a)
            q=deque()
            done=[0]*len(graph)
            while urgent or q:
                u=(urgent or q).popleft()
                if col[u]==done[u]:continue
                done[u]=src=col[u]
                for v,x in parents[u]:
                    self.visits+=1
                    if self.visits>8000000:raise OverflowError('steps')
                    if col[v]==1:continue
                    val=self.op(col[v],self.op(src,x,False),True)
                    if val!=col[v]:
                        col[v]=val
                        (urgent if val==1 else q).append(v)
            columns.append(col)
            if len(self.apply)>50000 or i==self.n-1:self.compact(columns,parents)
        return list(zip(*columns))
run("021",Path(sys.argv[1]))
