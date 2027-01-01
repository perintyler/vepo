from endpoint import *
from pathlib import Path
import json,sys
from math import comb

def best(a,b):
    if a is None or a[0]<b[0]:return b
    if a[0]>b[0]:return a
    return a[0],a[1]+b[1],min(a[2],b[2])

def terms(f):
    return tuple(sorted((m,i,v) for i,bag in enumerate([f.old,f.new]) for m,v in bag.items()))

class Solver:
    def __init__(self,f,mode):
        self.data=terms(f)
        self.U=f.U
        self.mode=mode
        self.w=Counter()
        self.memo={}
        self.order=sorted(bits(f.U),key=lambda b:(-sum(bool(b&m) for m,i,v in self.data),b))
    def charge(self,k,num,limit):
        self.w[k]+=num
        if self.w[k]>limit:raise OverflowError(k)
    def convolve(self,a,b):
        self.charge('merges',len(a)*len(b),5000000)
        out=[None]*(len(a)+len(b)-1)
        for i,(v,c,x) in enumerate(a):
            for j,(u,d,y) in enumerate(b):
                out[i+j]=best(out[i+j],(v+u,c*d,x|y))
        return out
    def split(self,U,items,mask,ones):
        self.charge('incidence',len(items),20000000)
        bag=Counter()
        gain=0
        for m,i,v in items:
            if not m&mask:
                bag[m,i]+=v
            elif not m&(mask^ones if i else ones):
                n=m&~mask
                if not n:gain+=v
                elif n&(n-1) or i:bag[n,i]+=v
                else:
                    gain+=v
                    bag[n,1]-=v
        key=tuple(sorted((m,i,v) for (m,i),v in bag.items() if v))
        return [(v+gain,c,x|ones) for v,c,x in self.solve(U^mask,key)]
    def solve(self,U,items):
        key=U,items
        if key in self.memo:
            self.w['hits']+=1
            return self.memo[key]
        self.charge('states',1,40000)
        self.charge('terms',len(items),650000)
        self.charge('cells',U.bit_count()+1,350000)
        out=self.visit(U,items)
        self.memo[key]=out
        return out
    def visit(self,U,items):
        n=U.bit_count()
        if not items:
            out=[(0,1,0)]
            for k,b in enumerate(bits(U),1):
                out.append((0,comb(n,k),out[-1][2]|b))
            return out
        if self.mode.startswith('fixed'):
            pivot=next(b for b in self.order if b&U) if self.mode=='fixed' else U&-U
        else:
            adj={b:0 for b in bits(U)}
            scores=Counter()
            self.charge('incidence',sum(m.bit_count() for m,i,v in items),20000000)
            for m,i,v in items:
                if m&(m-1):
                    for b in bits(m):
                        adj[b]|=m
                        scores[b]+=1
            free=union(b for b in adj if not adj[b])
            parts=[free] if free else []
            left=U^free
            while left:
                todo=left&-left
                block=0
                while todo:
                    block|=todo
                    todo=union(adj[b] for b in bits(todo))&~block
                parts.append(block)
                left^=block
            if len(parts)>1:
                self.w['products']+=1
                out=[(0,1,0)]
                for p in sorted(parts,key=int.bit_count):
                    out=self.convolve(out,self.solve(p,tuple(row for row in items if row[0]&p)))
                return out
            if free:
                assert free==U
                out=[(0,1,0)]
                for b in bits(free):
                    weights=[0,0]
                    for m,i,v in items:
                        if m==b:weights[i]+=v
                    out=self.convolve(out,[(weights[0],1,0),(weights[1],1,b)])
                return out
            pivot=max(scores,key=lambda b:(scores[b],-(adj[b].bit_count()),-b))
        lo=self.split(U,items,pivot,0)
        hi=self.split(U,items,pivot,pivot)
        self.charge('merges',len(hi),5000000)
        return [lo[0]]+[best(a,b) for a,b in zip(lo[1:],hi[:-1])]+[hi[-1]]
    def run(self):
        return self.solve(self.U,self.data)

def trial(f,tag,mode,folder):
    solver=Solver(f,mode)
    try:result=solver.run()
    except OverflowError as e:
        print(tag,mode,'cap',e,solver.w,flush=True)
        return
    for k,(v,c,x) in enumerate(result):
        assert x.bit_count()==k and f.total-f.cost(x)==v
    assert f.concrete(result[f.n//2][2])==f.total-result[f.n//2][0]
    print(tag,mode,'ok',f.total-result[f.n//2][0],result[f.n//2][1],solver.w,f.d.visits,flush=True)
    Path(folder,tag+mode+'.json').write_text(json.dumps([(f.total-v,c,x) for v,c,x in result]))
if __name__=='__main__':
    for tag in tags:
        f=Family(tag)
        for mode in ['dynamic','fixed','fixedlex']:trial(f,tag,mode,sys.argv[1])
