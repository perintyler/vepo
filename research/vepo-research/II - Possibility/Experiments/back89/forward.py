from back import *
def components(g):
    rev=[[] for _ in g]
    out=[[] for _ in g]
    for i,edges in enumerate(g):
        for j,t in edges:
            if not t:
                out[i].append(j)
                rev[j].append(i)
    seen=set()
    order=[]
    for i in range(len(g)):
        s=[i]
        while s:
            u=s.pop()
            if u<0:order.append(~u)
            elif u not in seen:
                seen.add(u)
                s.append(~u)
                s.extend(out[u])
    seen.clear()
    for i in reversed(order):
        if i in seen:continue
        q=[i]
        block=[]
        while q:
            u=q.pop()
            if u not in seen:
                block.append(u)
                seen.add(u)
                q.extend(rev[u])
        yield block
class Forward(Back):
    def backward(self,g,m):
        matrix=[None]*len(g)
        self.steps=Counter()
        for block in components(g):
            d=Manager(self.n)
            ids={0:0,1:1}
            def copy(u):
                self.steps['copies']+=1
                assert self.steps['copies']<=16000000
                if u not in ids:
                    i,l,h=d.node[u]
                    ids[u]=self.mk(i,copy(l),copy(h))
                return ids[u]
            row=tuple(copy(v) for v in d.reach(block[0],g,m))
            self.steps['apps']+=len(d.apply)
            self.steps['visits']+=d.visits
            self.steps['scc']+=1
            if self.steps['visits']>24000000 or self.steps['apps']>50000000:raise OverflowError('aggregate')
            for i in block:matrix[i]=row
        print('aggregate',self.steps,flush=True)
        return matrix
def run(tag,folder):
    graph,rows,n=inputs(base/'moment88',tag)
    m=[r[1] for r in rows]
    print('start',tag,n,len(rows))
    d=Forward(n)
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
    print(d.steps)
    print('work',d.stats(),flush=True)
run("021",Path(sys.argv[1]))
