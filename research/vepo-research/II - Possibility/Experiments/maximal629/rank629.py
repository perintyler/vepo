from data629 import *
def blocks(U,F,P,w):
    G={b:b for b in bits(U)}
    for e in (*F,*(union(q) for q in P)):
        w.charge('link',e.bit_count())
        for b in bits(e):G[b]|=e
    while U:
        B=U&-U
        Q=B
        while Q:
            b=Q&-Q
            Q=(Q^b)|(G[b]&~B)
            B|=G[b]
        yield B
        U^=B

class Family:
    def __init__(self,w):
        self.w=w
        self.tab=[('no',()),('set',0)]
        self.memo={self.tab[1]:1}
        self.scope=[0,0]
    def make(self,k,S):
        if k=='set':M=S
        else:
            M=0
            if k=='and' and 0 in S:return 0
            S=tuple(i for i in S if i!=int(k=='and'))
            if not S:return int(k=='and')
            if len(S)==1:return S[0]
            for i in S:
                if k=='and':assert not M&self.scope[i]
                M|=self.scope[i]
        t=(k,S)
        if t not in self.memo:
            self.w.charge("gates",1,200000)
            self.w.charge("arcs",0 if k=='set' else len(S),2000000)
            self.memo[t]=len(self.tab)
            self.tab.append(t)
            self.scope.append(M)
        return self.memo[t]
    def query(self,root,W):
        a=[(0,0)]
        for k,S in self.tab[1:]:
            if k=='set':a.append((sum(W.get(b,0) for b in bits(S)),1))
            elif k=='and':a.append((sum(a[i][0] for i in S),prod(a[i][1] for i in S)))
            else:
                best=max(a[i][0] for i in S)
                a.append((best,sum(a[i][1] for i in S if a[i][0]==best)))
        def select(u,i):
            assert 0<=i<a[u][1]
            k,S=self.tab[u]
            if k=='set':return S
            if k=='and':
                out=0
                for j in S:
                    i,r=divmod(i,a[j][1])
                    out|=select(j,r)
                return out
            for j in S:
                if a[j][0]!=a[u][0]:continue
                if i<a[j][1]:return select(j,i)
                i-=a[j][1]
            raise ValueError
        @cache
        def index(u,x):
            if x&~self.scope[u]:return None
            k,S=self.tab[u]
            if k=='set':return 0 if x==S else None
            i=0
            if k=='and':
                for j in reversed(S):
                    r=index(j,x&self.scope[j])
                    if r==None:return None
                    i=i*a[j][1]+r
                return i
            out=None
            for j in S:
                if a[j][0]==a[u][0]:
                    r=index(j,x)
                    if r!=None:
                        assert out==None
                        out=i+r
                    i+=a[j][1]
            return out
        def rank(x):
            try:return index(root,x)
            finally:index.cache_clear()
        return *a[root],lambda i:select(root,i),rank
def compile629(U,F,w,twins=True,split=True):
    dag=Family(w)
    def mini(rows):
        S=set(rows)
        if 0 in S:return (0,)
        def ok(t):
            x=t
            while True:
                x=(x-1)&t
                if not x:return True
                w.charge('probe',1)
                if x in S:return False
        return tuple(sorted(t for t in S if ok(t)))
    def trim(rows,A,B):
        w.charge("trim",len(rows))
        return mini(t&~A for t in rows if not t&B)
    def reduce_state(U,F,P,A,B):
        fixed=0
        while True:
            if A&B:return 0
            assert (A|B)&~U==0
            U&=~(A|B)
            fixed|=A
            F=trim(F,A,B)
            if F and not F[0]:return 0
            P=tuple(sorted({z for q in P if (z:=trim(q,A,B))!=(0,)}))
            if P and not P[0]:return 0
            B=union(e for e in F if e.bit_count()==1)
            A=U&~union(F)
            for q in P:A|=reduce(int.__and__,q)
            if not A|B:break
        result=[dag.make('set',fixed)]
        if U:
            for K in blocks(U,F,P,w) if split else [U]:
                w.charge('separate',len(F)+len(P))
                result.append(component(K,tuple(r for r in F if r&K),tuple(q for q in P if q[0]&K)))
        return dag.make('and',result)
    @cache
    def component(U,F,P):
        w.charge("states",1,200000)
        w.charge("cells",len(F)+sum(map(len,P)),2000000)
        links=defaultdict(list)
        for e in F:
            w.charge('incidence',e.bit_count())
            for b in bits(e):links[b].append(e^b)
        pivot=max(links,key=lambda b:(len(links[b]),-b))
        R=tuple(links[pivot])
        T=union(b for b in links if tuple(links[b])==R) if twins else pivot
        w['twins']+=T.bit_count()-1
        low=reduce_state(U,F,(*P,R),0,T)
        high=reduce_state(U,F,P,T,0)
        return dag.make('or',[low,high])
    try:return dag,reduce_state(U,F,(),0,0)
    finally:component.cache_clear()
def check(z,twins=True,split=True):
    w=Work()
    try:
        d,u=compile629(z.U,z.F,w,twins,split)
        print('result',twins,split,d.query(u,{})[:2],d.query(u,z.W)[:2])
        return d,u
    except OverflowError as exc:print("limit",str(exc))
    finally:print(dict(w))
if __name__=='__main__':
    for name in ["base","ground"]:
        z=Data(name)
        check(z)
