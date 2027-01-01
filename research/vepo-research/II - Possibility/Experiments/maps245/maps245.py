from solve243 import *
from pathlib import Path
from math import log2
def indices(m):
    for b in bits(m):yield b.bit_length()-1

def make(D,B):
    k=len(D[0])
    allowed=[{}for row in D]
    F=(1<<k)-1
    for (i,A),(j,H) in B:
        for a,x,b,y in [(i,A,j,H),(j,H,i,A)]:
            row=allowed[a].setdefault(b,[F]*k)
            for s in indices(x):row[s]&=~y
    S=[]
    for i,row in enumerate(D):
        seen={}
        for j,v in enumerate(row):
            h=seen.setdefault(v,j)
            assert all(T[h]==T[j]for T in allowed[i].values())
        S.append(sum(1<<j for j in seen.values()))
    return tuple(S),allowed

def fill(S,A):
    adj={i:set(row)for i,row in enumerate(A)}
    order=[]
    def score(i):
        return sum(b not in adj[a]for a,b in combinations(adj[i],2)),len(adj[i]),i
    width=peak=0
    while adj:
        i=min(adj,key=score)
        G=adj.pop(i)
        width=max(width,len(G))
        peak=max(peak,prod(S[j].bit_count()for j in G|{i}))
        order.append(i)
        for j in G:
            adj[j]|=G-{j}
            adj[j].remove(i)
    return order[::-1],width,peak

class Graph:
    def __init__(self,S,A,ac,order,w):
        self.w=w
        self.A=A
        self.order=order
        self.ac=ac
        self.memo={}
        self.nodes=[(-1,())] # empty product
        self.n=len(S)
        self.root=self.compile(S,list(range(self.n)))
    def close(self,S,queue):
        D=list(S)
        while queue:
            j=queue.pop()
            for i in self.A[j]:
                if not D[i]:continue
                T=self.A[i][j]
                v=sum(1<<a for a in indices(D[i])if T[a]&D[j])
                self.w.charge('supports',D[i].bit_count())
                if not v:return None
                if v!=D[i]:D[i]=v;queue.append(i)
        return tuple(D)
    def compile(self,S,dirty):
        if self.ac and dirty:
            S=self.close(S,dirty)
            if S is None:return -1
        if not any(S):return 0
        if S in self.memo:return self.memo[S]
        self.w.charge('states',1,200000)
        if self.order is not None:
            i=next(i for i in self.order if S[i])
        else:
            G={i:set()for i,m in enumerate(S)if m}
            for i in G:
                for j,T in self.A[i].items():
                    if j<=i or not S[j]:continue
                    self.w.charge('active',S[i].bit_count())
                    if any(S[j]&~T[a]for a in indices(S[i])):
                        G[i].add(j);G[j].add(i)
            U=set(G)
            cc=[]
            while U:
                comp={min(U)}
                todo=list(comp)
                while todo:
                    near=G[todo.pop()]-comp
                    comp|=near
                    todo.extend(near)
                U-=comp
                cc.append(comp)
            if len(cc)>1:
                ch=[]
                for comp in cc:
                    z=self.compile(tuple(m if h in comp else 0 for h,m in enumerate(S)),[])
                    if z<0:return self.emit(S,-1,[])
                    ch.append(z)
                return self.emit(S,-1,ch)
            i=max(G,key=lambda i:(len(G[i]),-S[i].bit_count(),-i))
        children=[]
        for a in indices(S[i]):
            D=list(S);D[i]=0;dirty=[]
            for j,T in self.A[i].items():
                self.w.charge('neighbors',1)
                if D[j] and D[j]&~T[a]:
                    D[j]&=T[a]
                    if not D[j]:break
                    dirty.append(j)
            else:
                z=self.compile(tuple(D),dirty)
                if z>=0:children.append((a,z))
        return self.emit(S,i,children)
    def emit(self,S,i,ch):
        z=-1
        if ch:
            self.w.charge('edges',len(ch),250000)
            z=len(self.nodes)
            self.nodes.append((i,ch))
        self.memo[S]=z
        return z
    def score(self,C):
        val=[]
        for i,ch in self.nodes:
            if i<0:
                cost=sum(val[z][0]for z in ch)
                count=prod(val[z][1]for z in ch)
            else:
                cost=min(C[i][a]+val[z][0]for a,z in ch)
                count=sum(val[z][1]for a,z in ch if C[i][a]+val[z][0]==cost)
            val.append((cost,count))
        return val
    def get(self,C,V,k):
        X=[None]*self.n
        def visit(r,k):
            assert 0<=k<V[r][1]
            i,ch=self.nodes[r]
            if i<0:
                for z in ch:
                    k,t=divmod(k,V[z][1])
                    visit(z,t)
                assert k==0
                return
            for a,z in ch:
                if C[i][a]+V[z][0]!=V[r][0]:continue
                if k<V[z][1]:
                    assert X[i]is None
                    X[i]=a;visit(z,k)
                    return
                k-=V[z][1]
            assert False
        visit(self.root,k)
        assert None not in X
        return tuple(X)

def test(D,B,targets,check):
    S,A=make(D,B)
    rev,width,peak=fill(S,A)
    degree=sorted(range(len(D)),key=lambda j:-len(A[j]))
    print('fill',width,peak,rev,degree)
    ref=None
    for label,ac,order in [('split',True,None),('split',False,None),('degree',True,degree),('fill',True,rev)]:
        w=Work()
        try:g=Graph(S,A,ac,order,w)
        except OverflowError as e:
            print(label,ac,'over',w,e)
            continue
        assert g.root>0
        print(label,ac,len(g.nodes),w,flush=True)
        ans=[]
        for t,C,expected in targets:
            for v,c in zip(D,C):assert all(c[v.index(b)]==x for b,x in zip(v,c))
            V=g.score(C)
            cost,count=V[g.root]
            if expected!=None:assert cost==expected
            R={0,count//2,count-1}
            samples={g.get(C,V,k)for k in R}
            assert len(samples)==len(R)
            for X in samples:
                assert check(X) and not violation(X,B)
                assert sum(c[j]for j,c in zip(X,C))==cost
            ans.append((t,cost,count,log2(count)))
        print('ans',ans,flush=True)
        if ref is None:ref=ans
        else:assert ref==ans
        del g
if __name__=='__main__':
    donors,targets=inputs(sys.argv[1:])
    w=Work()
    P,D,B,u,uses=generate([d for r,d in donors],w)
    print('generate',w)
    gold=[('all',[[0]*12 for i in D],0)]
    for line in (Path(__file__).parent.parent/'donors243'/'main.log').read_text().splitlines():
        if line.startswith('graph '):
            _,t,z=line.split(' ',2)
            X,C,*_=json.loads(z)
            gold.append((t,C,sum(c[j]for j,c in zip(X,C))))
    test(D,B,gold,lambda X:valid(X,u,uses))
