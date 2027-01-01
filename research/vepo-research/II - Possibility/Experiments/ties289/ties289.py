from fallback288 import *
from map_index import labels
from atomic_groups import union
from random import Random
def real289(args):
    D=read(args[0])
    cuts,failed=bounds(D)
    w=Work()
    path,blocks,clauses=compile_model(D,cuts,set(),True,w)
    stats,steps,val=solve(path,clauses,w)
    assert val==8
    t={x:j for j,C in enumerate(steps)for x in C}
    lo=propagate(path,clauses,w)
    hi={x:set(Y)for x,Y in lo.items()}
    for c in clauses:
        i,j=next((-a,b)for a in c for b in c if a<0<b and t[b]<=t[-a])
        hi[i].add(j)
    print('base',w)
    return path,clauses,lo,hi

def full(path,G,T):
    A={i:list(adj)for i,adj in G.items()}
    H=defaultdict(list)
    for v,p in path.items():
        if T>>p&1:H[p].append(v)
    for row in H.values():
        for i,j in zip(row,row[1:]+row[:1]):A[i].append(j)
    steps=scc(A)[::-1]
    return max(len({path[i]for i in row})for row in steps),steps

class Tie:
    def __init__(self,path,G,w):
        self.w=w
        self.V=sum(1<<p for p,n in Counter(path.values()).items()if n>1)
        L=scc(G)[::-1]
        idx={v:j for j,row in enumerate(L)for v in row}
        out=[0]*len(L)
        back=out.copy()
        self.base=0
        self.files=[]
        for k,row in enumerate(L):
            self.files.append(union(1<<path[i]for i in row))
            self.base=max(self.base,self.files[-1].bit_count())
            out[k]=back[k]=self.files[-1]
        for k,row in enumerate(L):
            for i in row:
                for j in G[i]:
                    assert idx[j]<=k
                    out[k]|=out[idx[j]]
        for k in range(len(L)-1,-1,-1):
            for i in L[k]:
                for j in G[i]:back[idx[j]]|=back[k]
        w.charge('projection',2*sum(map(len,G.values())))
        self.next={p:union(y for x,y in zip(self.files,out)if x>>p&1)&self.V for p in labels(self.V)}
        self.visit={p:sum(1<<k for k,x in enumerate(back)if x>>p&1)for p in labels(self.V)}
        self.returning={p:sum(1<<k for k,x in enumerate(out)if x>>p&1)for p in labels(self.V)}
        w.charge('masks',3*self.V.bit_count()*len(L))
    def eval(self,T):
        w=self.w
        assert not T&~self.V
        w.charge('queries',1,5000)
        w.charge('closure',T.bit_count()**2)
        after={p:self.next[p]&T for p in labels(T)}
        for p in after:
            for q in after:
                if after[q]>>p&1:after[q]|=after[p]
        groups=defaultdict(list)
        for p,row in after.items():groups[row].append(p)
        ans=self.base
        for row in groups.values():
            X=union(self.visit[p]for p in row)&union(self.returning[p]for p in row)
            w.charge('internal',X.bit_count())
            ans=max(ans,union(self.files[k]for k in labels(X)).bit_count())
        return ans
def check(path,G,T,clauses):
    k,steps=full(path,G,T)
    w=Work()
    verify(path,clauses,steps,w)
    times=Counter(p for C in steps for p in set(path[i]for i in C))
    return k,sum(n>1 for n in times.values()),sum(times.values()),len(steps)
if __name__=='__main__':
    path,clauses,lo,hi=real289(sys.argv[1:])
    for name,G in [('lower',lo),('upper',hi)]:
        w=Work()
        f=Tie(path,G,w)
        ban={p:f.eval(1<<p)for p in labels(f.V)if f.eval(1<<p)>8}
        print(name,f.V.bit_count(),f.base,f.eval(f.V),len(ban),ban)
        assert f.eval(f.V)==full(path,G,f.V)[0]
        eligible=[p for p in labels(f.V)if p not in ban]
        rng=Random(289)
        counts=Counter(path.values())
        orders=[eligible,eligible[::-1],sorted(eligible,key=counts.get),sorted(eligible,key=lambda i:-counts[i])]+[rng.sample(eligible,len(eligible))for i in range(6)]
        for order in orders:
            T=0
            for p in order:
                if f.eval(T|1<<p)<=8:T|=1<<p
            assert f.eval(T)==full(path,G,T)[0]
            print(name,(f.V^T).bit_count(),list(labels(f.V^T)),check(path,G,T,clauses)if name=='upper'else '-')
        print(w,flush=True)
