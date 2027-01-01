from fixed252 import *
from math import gcd
class Push:
    def __init__(self,g,proj,w):
        self.N=[(-1,())]
        self.unique={}
        self.mass=[1]
        self.w=w
        values=[(1,0)]
        for i,ch in g.nodes[1:]:
            branches=defaultdict(Counter)
            for a,z in ch:
                m,h=values[z]
                branches[proj[i][a]][h]+=m
            values.append(self.merge(i,branches))
        self.factor,self.root=values[g.root]
        assert self.factor*self.mass[self.root]==g.score([[0]*12]*g.n)[g.root][1]
    def merge(self,i,branches):
        ch=[(a,*self.combine(S))for a,S in sorted(branches.items())]
        d=gcd(*(m for a,m,h in ch))
        key=(i,tuple((a,m//d,h)for a,m,h in ch))
        if key not in self.unique:
            self.w.charge('weighted_nodes',1,200000)
            self.w.charge('weighted_edges',len(ch),1500000)
            self.unique[key]=len(self.N)
            self.N.append(key)
            self.mass.append(sum(m*self.mass[h]for a,m,h in key[1]))
        return d,self.unique[key]
    def combine(self,S):
        if len(S)==1:
            h,m=next(iter(S.items()))
            return m,h
        d=gcd(*S.values())
        m,h=self.summation(tuple(sorted((h,m//d)for h,m in S.items())))
        return d*m,h
    @lru_cache(30000)
    def summation(self,parts):
        B=defaultdict(Counter)
        i=self.N[parts[0][0]][0]
        assert i>=0
        for h,m in parts:
            j,ch=self.N[h]
            assert i==j
            self.w.charge('merge',len(ch))
            for a,k,z in ch:B[a][z]+=k*m
        return self.merge(i,B)

def pushed(add,z,L,R,order,A,w):
    pairs=cyclic(L,R,A,w)
    graphs=[]
    for s,(U,V) in enumerate(((L,R),(R,L))):
        proj=[]
        for i,x in enumerate(U):
            near=[j for j in A[i]if ((j,i)if s else (i,j))in pairs]
            symbols={}
            proj.append({a:symbols.setdefault(tuple(A[i][j][a]&V[j]for j in near),a)for a in indices(x)})
        g=Graph(U,A,True,[i for t,i in order if t==s],w)
        graphs.append(Push(g,proj,w))
    ix={v:i for i,v in enumerate(order)}
    @lru_cache(None)
    def solve(a,b,z):
        w.charge('join',1,200000)
        if z<=0:return ((-z,graphs[0].mass[a]*graphs[1].mass[b]),)
        u,v=graphs[0].N[a][0],graphs[1].N[b][0]
        t=min(ix.get((0,u),len(order)),ix.get((1,v),len(order)))
        assert add.top(z)>=t
        side,i=order[t]
        total=Counter()
        for k,m,c in graphs[side].N[(a,b)[side]][1]:
            q=add.step(z,t,k)
            vals=solve(a,c,q)if side else solve(c,b,q)
            w.charge('join_rows',len(vals))
            for val,num in vals:total[val]+=m*num
        w.charge('hist_slots',len(total),2000000)
        return tuple(sorted(total.items()))
    a,b=graphs
    ans={h:m*a.factor*b.factor for h,m in solve(a.root,b.root,z)}
    assert sum(ans.values())==prod(g.factor*g.mass[g.root]for g in graphs)
    return ans

if __name__=='__main__':
    S,A,L,R=inputs252()
    orders=[fill(S,A)[0],sorted(range(len(S)),key=lambda j:-len(A[j]))]
    order=[(s,i)for i in orders[int(sys.argv[1])]for s in range(2)]
    w=Work()
    try:
        add,z=diagram(S,A,L,R,order,w,{20,21,22,45,46},20)
        print('result',pushed(add,z,L,R,order,A,w))
    except OverflowError as e:print('cap',e)
    finally:print(w)
