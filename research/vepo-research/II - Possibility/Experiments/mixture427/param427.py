from hull427 import *
from length411 import acquire
from spelling_cost import subsets,Work
from pathlib import Path
from collections import defaultdict
from itertools import chain
import sys,json
class Param:
    def __init__(self,n,old,new,A,B,L):
        self.n=n
        self.L=L
        p=sorted(old|new|set(A)|set(B))
        self.bits={s:1<<i for i,s in enumerate(p)}
        self.old=self.mask(old)
        self.fixed=self.mask(old&new)
        self.opt=self.mask(old^new)
        queries=self.mask(set(A)|set(B))
        self.mass=line(sum(A.values()),sum(B.values()))
        self.planes=[[self.mask(s for s,w in c.items() if w>>i&1) for i in range(max(c.values(),default=0).bit_length())] for c in [A,B]]
        self.cols=[]
        for i in range(n):
            g=defaultdict(int)
            for s,x in self.bits.items():g[s[i]]|=x
            self.cols.append(list(g.values()))
            L.charge("index",len(p))
        self.memo={}
        self.roots=[]
        for col in self.cols:
            terms=[]
            for b in col:
                f=self.fixed&b
                o=self.opt&b
                q=queries&b
                if q and (f or o):
                    L.charge("table",1<<o.bit_count(),2_000_000)
                    values={}
                    for v in subsets(o):
                        d=f|v
                        pos=line(*(w*(n-1) for w in self.weight(d)))
                        t=plus(pos,self.dp(d,q&~d))
                        values[v]=t
                        L.charge("pieces",len(t))
                    terms.append((o,values))
            self.roots.append(terms)
    def mask(self,words):return sum(self.bits[s] for s in words)
    def weight(self,r):
        return tuple(sum((r&v).bit_count()<<i for i,v in enumerate(planes)) for planes in self.planes)
    def dp(self,d,r):
        if not d or not r:return Z
        if (d,r) in self.memo:return self.memo[d,r]
        self.L.charge("states",1,200000)
        todo=[]
        for col in self.cols:
            self.L.charge("classes",len(col))
            parts=[(d&v,r&v) for v in col if d&v and r&v]
            if parts==[(d,r)]:continue
            x,y=self.weight(sum(b for a,b in parts))
            todo.append((x+y,x,y,parts))
            if not parts:break
        res=()
        for _,u,v,parts in sorted(todo):
            if any(x<=u and y<=v for x,y in res):
                continue
            t=Z
            for a,b in parts:t=plus(t,self.dp(a,b))
            res=hull(res+t)
        assert res
        val=plus(line(*self.weight(r)),res)
        self.memo[d,r]=val
        return val
    def value(self,d):
        if not d:return Z
        assert d&self.fixed==self.fixed and not d&~(self.opt|self.fixed)
        allcost=[]
        for terms in self.roots:
            cost=self.mass
            for mask,values in terms:
                self.L.charge("prefix",1)
                cost=plus(cost,values[mask&d])
            allcost.extend(cost)
        return hull(allcost)
def load():
    (a,A),(b,B)=acquire(sys.argv[1])
    L=Work()
    ts={k:Param(k,a[k],b[k],A[k],B[k],L) for k in sorted(a.keys()|b.keys())}
    order=json.loads((Path(__file__).parent.parent/"proof426/spelling_order.json").read_bytes())
    print("charges",dict(L))
    return ts,[s.encode() for s in order],L
def prefixes(ts,order,L):
    d={k:t.old for k,t in ts.items()}
    groups={k:ts[k].value(x) for k,x in d.items()}
    heights=Counter(map(len,groups.values()))
    vals=[]
    for s in [None]+order:
        if s:
            k=len(s)
            d[k]^=ts[k].bits[s]
            groups[k]=ts[k].value(d[k])
            heights[len(groups[k])]+=1
        H=Z
        for v in groups.values():
            L.charge("sums",len(H)+len(v))
            H=plus(H,v)
        vals.append(H)
    print("heights",sorted(heights.items()))
    print("mixes",len(vals),min(map(len,vals)),max(map(len,vals)),len(set(chain.from_iterable(map(knots,vals)))))
    return vals
if __name__=="__main__":
    ts,order,L=load()
    vals=prefixes(ts,order,L)
    for i in [0,1,321,591,642]:
        H=vals[i]
        print(i,len(H),H[0],H[-1],evaluate(H,1,1),str(list(knots(H))[:4]))
    print("total",dict(L))
