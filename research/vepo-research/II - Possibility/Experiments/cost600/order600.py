from cost600 import *
from ordinal_diagram import min_fill
def reorder(dag,Q,O):
    nxt=Diagram(len(O))
    pos={i:j+1 for j,i in enumerate(O)}
    @cache
    def convert(u):
        if u<2:return u
        i,l,h=dag.nodes[u]
        k=pos[i-1]
        return nxt.apply(nxt.apply(nxt.literal(-k),convert(l)),nxt.apply(nxt.literal(k),convert(h)),True)
    R={convert(u):a for u,a in sorted(Q.items())}
    convert.cache_clear()
    return nxt,R
class Layer(Scalar):
    def build(self,Q):
        dag=self.dag
        w=self.w
        rows=defaultdict(list)
        for u,a in Q.items():rows[dag.nodes[u][0]].append((u,a))
        cells=Work()
        levels=Counter()
        @cache
        def visit(i,key):
            if i>dag.n:
                assert not key
                return 0,0
            cells.charge('memo',len(key)+1,400000)
            levels[i]+=1
            w.charge('states',1,150000)
            L=list(key)+rows[i]
            w.charge('terms',len(L))
            branches=[]
            for t in (1,2):
                q=Counter()
                for u,a in L:
                    j=dag.nodes[u]
                    q[j[t] if j[0]==i else u]+=a
                z,v=visit(i+1,tuple(sorted((u,a) for u,a in q.items() if u>=2 and a)))
                branches.append((z+q[1],v))
            (a,l),(b,h)=branches
            return a,self.make(i,l,h,b-a)
        try:return visit(1,())
        finally:
            w['peak']=cells['memo']
            w['width']=max(levels.values(),default=0)
            visit.cache_clear()
def orders(dag,Q,S,w):
    sets=[set(bits(dag.supports[u])) for u in Q]
    G={i:set().union(*(T for T in sets if i in T))-{i} for i in bits(S)}
    O,W=min_fill(G,w)
    print('minfill',max(W),sum(1<<v for v in W),dict(w))
    yield 'source',sorted(G)
    yield 'minfill',O
    left=set(G)
    O=[]
    while left:
        def rank(i):
            w.charge('rank',len(sets))
            return (sum(bool(T&left-{i})-bool(T-left) for T in sets if i in T),len(G[i]&left),i)
        i=min(left,key=rank)
        O.append(i)
        left.remove(i)
    yield 'incidence',O
    def dfs(left):
        if not left:return []
        w.charge('dfs',len(left)**2)
        top=max(left,key=lambda i:(len(G[i]&left),-i))
        left.remove(top)
        parts=[]
        while left:
            q=[min(left)]
            left.remove(q[0])
            for i in q:
                add=G[i]&left
                left-=add
                q.extend(add)
            parts.append(q)
        return [top]+[i for q in sorted(parts,key=len) for i in dfs(set(q))]
    yield 'separator',dfs(set(G))
def main():
    p,D,dag,b,Q,ix=read()
    S,F=factors(dag,Q)[0]
    w=Work()
    for tag,O in orders(dag,F,S,w):
        for rev in [False,True]:
            k=Work()
            d,R=reorder(dag,F,O[::-1] if rev else O)
            a=Layer(d,k)
            try:
                z,v=a.build(R)
                status='pass'
            except OverflowError:status='abort'
            print(tag,rev,status,len(d.nodes),len(d.ops),len(a.nodes),dict(k))
    print('ordering',dict(w))
if __name__=='__main__':main()
