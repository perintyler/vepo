from compile448 import *
from poly432 import transform
from random import Random
def polynomials(t,L):
    result={}
    for i,terms in enumerate(t.roots):
        q={}
        for m,values in terms:
            row=transform(values.copy(),m,L)
            q[0]=q.get(0,0)+row.pop(0)
            q.update((x,v) for x,v in row.items() if v)
        result[i]=q
    return result
def subtract(a,b):
    z=a.copy()
    for x,c in b.items():z[x]=z.get(x,0)-c
    return {x:c for x,c in z.items() if c}
def reduce(F,L):
    # Compare at zero first. Lexically earlier root wins exact ties.
    keep={}
    for i in sorted(F,key=lambda i:(F[i].get(0,0),i)):
        a=F[i]
        for j,b in keep.items():
            L.charge("dominance",len(a)+len(b))
            diff=subtract(a,b)
            lower=sum(c for m,c in diff.items() if not m or c<0)
            if lower>0 or (lower==0 and i>j):break
        else:keep[i]=a
    base=keep[min(keep)]
    return {j:subtract(keep[j],base) for j in sorted(keep)}
def branch(F,b,on):
    out={}
    for i,q in F.items():
        row={}
        for x,c in q.items():
            if on or not x&b:
                j=x&~b
                row[j]=row.get(j,0)+c
        out[i]=row
    return out
class Decision:
    def __init__(self,L,kind):
        self.L=L
        self.kind=kind
        self.nodes=[]
        self.table={}
        self.memo={}
        self.used=set()
    def make(self,F):
        V=reduce(F,self.L)
        if len(V)==1:
            i=next(iter(V))
            self.used.add(i)
            return ~i
        key=tuple((j,tuple(sorted(q.items()))) for j,q in V.items())
        if key in self.memo:return self.memo[key]
        self.L.charge("states",1,200000)
        self.L.charge("terms",sum(len(q)+1 for q in V.values()),2000000)
        idx={}
        for row in V.values():
            for m,c in row.items():
                for b in bits(m):
                    self.L.charge("votes",1)
                    idx[b]=idx.get(b,0)+abs(c)
        b=min(idx) if self.kind==0 else max(idx,key=lambda v:(idx[v],-v))
        low=self.make(branch(V,b,False))
        high=self.make(branch(V,b,True))
        if low==high:z=low
        else:
            spec=(b,low,high)
            if spec not in self.table:
                self.table[spec]=len(self.nodes)
                self.nodes.append(spec)
            z=self.table[spec]
        self.memo[key]=z
        return z
    def get(self,z,d):
        depth=0
        while z>=0:
            b,lo,hi=self.nodes[z]
            z=hi if d&b else lo
            depth+=1
        return ~z,depth
    def height(self,z):
        depth=[]
        for b,lo,hi in self.nodes:
            depth.append(1+max(depth[q] if q>=0 else 0 for q in [lo,hi]))
        return depth[z] if z>=0 else 0
def measure(data,kind):
    L=Work()
    rng=Random(449)
    rows=[]
    for t in data:
        i=t.n
        D=Decision(L,kind)
        print("before",i,dict(L),flush=True);root=D.make(polynomials(t,L));print("after",i,len(D.nodes),len(D.used),D.height(root),flush=True)
        for x in [t.old,t.new]+[t.fixed|(t.optional&rng.getrandbits(t.optional.bit_length())) for _ in range(40)]:
            if x:
                L.charge("sample",sum(map(len,t.roots)))
                assert D.get(root,x)[0]==t.choose(x)[1]
        def entries(S):
            return sum(1<<(t.optional&b).bit_count() for j in S for b in t.columns[j].values() if b&(t.optional|t.fixed))
        rows.append((i,len(D.used),len(D.nodes),D.height(root),entries(D.used),entries(range(t.n))))
    print("mode",kind,"totals",list(map(sum,zip(*rows))),"maximum",list(map(max,zip(*rows))),dict(L),flush=True)
    print("hard",sorted(rows,key=lambda r:-r[2])[:10])
def main():
    (a,_),(b,B)=acquire(sys.argv[1])
    W=Work()
    data=[Dictionary(n,a[n],b[n],B[n],W) for n in sorted(a.keys()|b.keys())]
    print("work",dict(W),flush=True)
    for kind in [1,0]:
        try:measure(data,kind)
        except OverflowError as e:print("cap",kind,e)
if __name__=="__main__":main()
