from shape252 import *
from functools import lru_cache

class ADD:
    def __init__(self,D,w):
        self.D=D
        self.w=w
        self.N=[(len(D),None)]
        self.memo={}
    def node(self,i,ch):
        if len(set(ch))==1:return ch[0]
        key=(i,tuple(ch))
        if key not in self.memo:
            self.w.charge('add',1,200000)
            self.w.charge('children',len(ch))
            self.memo[key]=len(self.N)
            self.N.append(key)
        return self.memo[key]
    def top(self,z):return self.N[max(0,z)][0]
    def step(self,z,i,a):
        if self.top(z)!=i:return z
        return self.N[z][1][self.D[i].index(a)]
    def op(self,t,x,y):
        if x>y:x,y=y,x
        if t=='or':
            if x==-1:return x
            if x==0 or x==y:return y
        if t=='and':
            if x==0 or y==0:return 0
            if x==-1 or x==y:return y
        if t=='plus':
            if x==0:return y
            if y==0:return x
            if y<0:return x+y
        return self.apply(t,x,y)
    @lru_cache(180000)
    def apply(self,t,x,y):
        i=min(self.top(x),self.top(y))
        self.w.charge('apply',len(self.D[i]))
        return self.node(i,[self.op(t,self.step(x,i,a),self.step(y,i,a))for a in self.D[i]])
    def arc(self,i,j,T):
        def test(key):return -int(not T[key[i]]>>key[j]&1)
        p,q=sorted([i,j])
        return self.node(p,[self.node(q,[test({p:a,q:b})for b in self.D[q]])for a in self.D[p]])

def closure(add,edges,r):
    near={r:-1}
    for _ in range(len(add.D)):
        before=near.copy()
        for (i,j),edge in edges.items():
            v=add.op('and',near.get(i,0),edge)
            if v:near[j]=add.op('or',near.get(j,0),v)
        if near==before:return near
    assert False

def diagram(S,A,L,R,order,w,K,root):
    H=envelope(L,R,A,w)
    B=bounds({v:[z for z in H[v]if z[0]not in K]for v in H if v[0]not in K})
    assert not B or B[0][0]<=len(K)
    pair=cyclic(L,R,A,w)
    guaranteed={i:[j for j in K if (i,j)in pair and len(pair[i,j])==L[i].bit_count()*R[j].bit_count()]for i in K}
    assert root in K and len(scc(guaranteed))==1
    D=[list(indices([L,R][s][i]))for s,i in order]
    add=ADD(D,w)
    idx={v:i for i,v in enumerate(order)}
    E={(i,j):add.arc(idx[0,i],idx[1,j],A[i][j])for i,j in sorted(pair)}
    M=closure(add,E,root)
    N=closure(add,{(j,i):z for (i,j),z in E.items()},root)
    z=0
    for i in sorted(M.keys()&N.keys()):
        z=add.op('plus',z,add.op('and',M[i],N[i]))
    return add,z

def evaluate(add,z,L,R,order,A,w):
    graphs=[Graph(S,A,True,[i for t,i in order if s==t],w)for s,S in enumerate((L,R))]
    counts=[g.score([[0]*12]*len(A))for g in graphs]
    ix={v:i for i,v in enumerate(order)}
    @lru_cache(None)
    def solve(a,b,z):
        w.charge('join',1,200000)
        if z<=0:return ((-z,counts[0][a][1]*counts[1][b][1]),)
        u,v=graphs[0].nodes[a][0],graphs[1].nodes[b][0]
        t=min(ix.get((0,u),len(order)),ix.get((1,v),len(order)))
        assert add.top(z)>=t
        side,i=order[t]
        total=Counter()
        for k,c in graphs[side].nodes[(a,b)[side]][1]:
            q=add.step(z,t,k)
            vals=solve(a,c,q)if side else solve(c,b,q)
            w.charge('join_rows',len(vals))
            for val,num in vals:total[val]+=num
        w.charge('hist_slots',len(total),2000000)
        return tuple(sorted(total.items()))
    ans=dict(solve(graphs[0].root,graphs[1].root,z))
    assert sum(ans.values())==prod(t[g.root][1]for t,g in zip(counts,graphs))
    return ans

if __name__=='__main__':
    S,A,L,R=inputs252()
    order=[(s,i)for i in sorted(range(len(S)),key=lambda j:-len(A[j]))for s in range(2)]
    w=Work()
    try:
        add,z=diagram(S,A,L,R,order,w,{20,21,22,45,46},20)
        print('diagram',z,w,flush=True)
        print('result',evaluate(add,z,L,R,order,A,w))
    finally:print(w)
