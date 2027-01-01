from bucket import *
from math import gcd
from collections import defaultdict

class Contract:
    def __init__(self,n):
        self.n=n
        self.work=Counter()
        self.memo={}
        self.prior=[]
        self.ids={}
        self.branch={}
    def charge(self,k=1):
        if self.work['ops']+k>10_000_000: raise Stop('work')
        self.work['ops']+=k
    def store(self,k):
        if self.work['cells']+k>1_000_000: raise Stop('storage')
        self.work['cells']+=k
    def intern(self,d):
        factor=gcd(*d.values())
        key=tuple(sorted((x,z//factor) for x,z in d.items()))
        if key not in self.ids:
            self.store(2*len(key))
            self.ids[key]=len(self.prior)
            self.prior.append(key)
        return factor,self.ids[key]
    def convolve(self,left,right,fn):
        d=Counter()
        for x,z in self.prior[left]:
            for y,h in self.prior[right]:
                self.charge()
                d[fn(x)+y]+=z*h
        return self.intern(d)
    def compute(self,r,e):
        r,e,sizes=simplify(r,e,support(r+e))
        start={}
        for v,m in sizes.items():
            _,start[v]=self.intern({(2*k-m)*(2*self.n+1)-m:comb(m,k) for k in range(m+1)})
        extra={(-a,b) for a,b in e}
        ans=self.rec(start,{(-a,b) for a,b in r},extra)
        scale=1<<(self.n-sum(sizes.values()))
        ans=Counter({x:z*scale for x,z in ans.items()})
        assert sum(ans.values())==1<<self.n and min(ans)>=0
        return ans

    def rec(self,d,edges,extra):
        self.charge()
        pred={v:set() for v in d}
        succ={v:set() for v in d}
        for a,b in edges:
            pred[b].add(a)
            succ[a].add(b)
        special=set(y for x in extra for y in x)
        useful=set(special)
        todo=list(special)
        while todo:
            i=todo.pop()
            for j in (succ[i]|pred[i])-useful:
                useful.add(j)
                todo.append(j)
        if len(useful)<len(d):
            scale=1
            for x in set(d)-useful:
                scale*=sum(c for _,c in self.prior[d[x]])
            a=self.rec({x:d[x] for x in useful},{(x,y) for x,y in edges if x in useful},extra) if useful else {0:1}
            return {k:h*scale for k,h in a.items()}

        # Common reductions with no conditioning.
        choices=[]
        for x in sorted(set(d)-special):
            p,q=pred[x],succ[x]
            vals=self.prior[d[x]]
            lo,hi=vals[0][0],vals[-1][0]
            if len(p)==0 and len(q)==1: choices.append((0,x,1,'leaf'))
            elif len(q)==0 and len(p)==1: choices.append((0,x,0,'leaf'))
            elif lo>=0 and len(q)<=1: choices.append((-len(p),x,1,'sign'))
            elif hi<=0 and len(p)<=1: choices.append((-len(q),x,0,'sign'))
        if choices:
            _,x,direction,kind=min(choices)
            self.work[kind]+=1
            p,q=pred[x],succ[x]
            target=q if direction else p
            sub=d.copy()
            idx=sub.pop(x)
            if not target:
                scale=sum(z for _,z in self.prior[idx])
            else:
                j,=target
                fn=(lambda w:max(0,w)) if direction else (lambda w:min(0,w))
                scale,sub[j]=self.convolve(idx,d[j],fn)
            new={(a,b) for a,b in edges if x not in (a,b)}|{(a,b) for a in p for b in q}
            ans=self.rec(sub,new,extra)
            return {k:h*scale for k,h in ans.items()}

        key=(tuple(sorted(d.items())),tuple(sorted(edges)),tuple(sorted(extra)))
        if key in self.memo:
            self.work['hit']+=1
            return self.memo[key]
        if len(self.memo)>=100000: raise Stop('profiles')
        self.store(len(d)+len(edges)+len(extra))
        self.work['cases']+=1
        # Branch on a sign only if it unlocks a contraction.
        candidates=[]
        for x in sorted(set(d)-special):
            vals=self.prior[d[x]]
            a,b=len(pred[x]),len(succ[x])
            if vals[0][0]<0<vals[-1][0] and min(a,b)<=1:
                candidates.append((max(a,b),int(min(a,b)==0),-x))
        result=Counter()
        if candidates:
            _,_,i=max(candidates)
            x=-i
            for direction in (True,False):
                weights={w:z for w,z in self.prior[d[x]] if (w>0)==direction}
                factor,index=self.intern(weights)
                for k,h in self.rec({**d,x:index},edges,extra).items():
                    result[k]+=factor*h
        else:
            # Enumerate terminal weight values, never original preference assignments.
            self.work['terminal']+=1
            self.work['width']=max(self.work['width'],len(d))
            if len(d)>12: raise Stop('width')
            v=sorted(d)
            combos=list(range(1<<len(v)))
            words=[sum(1<<u for i,u in enumerate(v) if m>>i&1) for m in combos]
            self.charge(len(words))
            good=[x for x in words if all(not x>>a&1 or x>>b&1 for a,b in edges)]
            strict={x for x in good if all(not x>>a&1 or x>>b&1 for a,b in extra)}
            vals=[([i for i,u in enumerate(v) if x>>u&1],x in strict) for x in good]
            for entries in product(*(self.prior[d[x]] for x in v)):
                self.charge(len(vals))
                self.work['rows']+=1
                old=new=0
                for selected,both in vals:
                    total=sum(entries[i][0] for i in selected)
                    old=max(old,total)
                    if both: new=max(new,total)
                ways=1
                for _,h in entries: ways*=h
                result[old-new]+=ways
        self.store(len(result)*2)
        self.memo[key]=result
        return result

def real():
    n,r,e=source(sys.argv[1])
    c=Contract(n)
    try: summary(c.compute(r,e),n)
    except Stop as error: print('capped',error)
    print(dict(c.work))
if __name__=='__main__': real()
