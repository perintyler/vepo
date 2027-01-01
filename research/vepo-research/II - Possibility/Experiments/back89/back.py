from moment import *
class Back(Manager):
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
        return list(zip(*columns))
    def refines(self,a,b):
        return all(x==1 or y==0 or x==y or self.op(x,y,False)==y for x,y in zip(a,b,strict=True))

def run(tag,folder):
    graph,rows,n=inputs(base/'moment88',tag)
    m=[r[1] for r in rows]
    print('start',tag,n,len(rows))
    d=Back(n)
    try:
        matrix=d.backward(graph,m)
        print('back',d.stats(),'distinct',len(set(matrix)),flush=True)
        powers=[]
        for row,f in zip(rows,matrix):
            name,_,lo,hi=row
            always=sum(1<<i for i,v in enumerate(f) if v==1)
            ever=sum(1<<i for i,v in enumerate(f) if v)
            assert not lo&~always and not ever&~hi
            c,b=divmod(d.count(f),1<<n)
            assert not b and 1<<always.bit_count()<=c<=1<<ever.bit_count()
            powers.append(c)
        best=max(range(len(rows)),key=lambda i:(powers[i],rows[i][0]))
        ans=matrix[best]
        print('maximum',best,rows[best][0],powers[best],math.log2(powers[best]),'ties',powers.count(powers[best]),'sum',sum(powers))
        dominated=[d.refines(ans,f) for f in matrix]
        remain=sorted([i for i,y in enumerate(dominated) if not y],key=lambda i:-powers[i])
        print('remain',len(remain),'sum',sum(powers[i] for i in remain),'top',[(rows[i][0],round(math.log2(powers[i]),4)) for i in remain[:6]])
        def key(i,x,y):return (rows[i][x].bit_count(),rows[i][y].bit_count(),rows[i][0])
        roots=list(dict.fromkeys([best]+[max(range(len(rows)),key=lambda i:key(i,x,y)) for x,y in [(3,2),(2,3)]]))
        for r in roots:
            before=d.visits
            d.visits=0
            assert tuple(d.reach(r,graph,m))==matrix[r] and d.visits<=200000
            d.visits+=before
            assert all(direct(x,r,graph,m)==d.value(x,matrix[r]) for x in [0,(1<<n)-1])
            print('forward',r,rows[r][0],powers[r])
        # all root endpoint masks using fixed graphs and worklists
        for x in [0,(1<<n)-1]:
            prev=[[] for _ in rows]
            for i,edges in enumerate(graph):
                for v,t in edges:
                    if not t or bool(x>>(abs(t)-1)&1)==(t>0):prev[v].append(i)
            out=m.copy()
            q=deque(range(len(m)))
            while q:
                u=q.popleft()
                for v in prev[u]:
                    if out[u]&~out[v]:
                        out[v]|=out[u]
                        q.append(v)
            assert all(mask==d.value(x,f) for mask,f in zip(out,matrix))
        (folder/(tag+'.json')).write_text(json.dumps([n,d.node,matrix,powers,best],separators=(',',':')))
    except OverflowError as exc:print('abstain',exc)
    print('work',d.stats(),flush=True)
if __name__=='__main__':
    for tag in ['021','604','513','615','402']:run(tag,Path(sys.argv[1]))
