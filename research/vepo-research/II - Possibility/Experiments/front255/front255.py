from project254 import *
def front(add,z,L,R,order,A,w,mode=True):
    pairs=cyclic(L,R,A,w)
    graphs=[]
    for s,(U,V) in enumerate(((L,R),(R,L))):
        proj=[]
        for i,x in enumerate(U):
            near=[j for j in A[i]if ((j,i)if s else (i,j))in pairs]
            symbols={}
            proj.append({a:symbols.setdefault(tuple(A[i][j][a]&V[j]for j in near),a)for a in indices(x)})
        g=Graph(U,A,True,[i for t,i in order if t==s],w)
        graphs.append(Push(g,proj,w)if mode else Plain(g))
    a,b=graphs
    table={(a.root,b.root,z):a.factor*b.factor}
    hist=Counter()
    for t,(side,i) in enumerate(order):
        after=defaultdict(int)
        w.charge('join_visits',len(table))
        w['wide']=max(w['wide'],len(table))
        while table:
            (x,y,v),mass=table.popitem()
            if v<=0:
                hist[-v]+=mass*a.mass[x]*b.mass[y]
                continue
            assert add.top(v)>=t
            h,ch=graphs[side].N[(x,y)[side]]
            assert h==i
            w.charge('transfer',len(ch))
            for k,m,c in ch:
                u=add.step(v,t,k)
                p,q=(x,c)if side else (c,y)
                if u<=0:hist[-u]+=mass*m*a.mass[p]*b.mass[q]
                else:after[p,q,u]+=mass*m
            w['peak']=max(w['peak'],len(table)+len(after))
            if w['peak']>200000:
                print('stop',t,side,i)
                raise OverflowError('live')
        table=after
    assert not table
    assert sum(hist.values())==prod(g.factor*g.mass[g.root]for g in graphs)
    return dict(sorted(hist.items()))

class Plain:
    def __init__(self,g):
        self.factor=1
        self.root=g.root
        self.mass=[m for _,m in g.score([[0]*12]*g.n)]
        self.N=[(i,[(a,1,z)for a,z in ch])for i,ch in g.nodes]

if __name__=='__main__':
    S,A,L,R=inputs252()
    opts=[fill(S,A)[0],sorted(range(len(S)),key=lambda j:-len(A[j]))]
    order=[(s,i)for i in opts[int(sys.argv[1])]for s in range(2)]
    for mode in (True,False):
        w=Work()
        try:
            add,z=diagram(S,A,L,R,order,w,{20,21,22,45,46},20)
            ans=front(add,z,L,R,order,A,w,mode)
            assert max(ans)==18 and min(ans)==5 and sum(ans.values())==5272302903999661670400*32457001796558807629824000
            print('result',ans)
        except OverflowError as e:print('cap',e)
        finally:
            print(mode,w,flush=True)
            ADD.apply.cache_clear()
            Push.summation.cache_clear()
