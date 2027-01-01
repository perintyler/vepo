"""Smooth decision-DNNF, evaluation and conditional optimization."""
from collections import Counter,defaultdict

class Limit(Exception):
    pass

def support(f):
    return {abs(l) for c in f for l in c}

def split(f):
    parent={x:x for x in support(f)}
    def find(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]
            x=parent[x]
        return x
    for c in f:
        for v in c[1:]:
            parent[find(abs(v))]=find(abs(c[0]))
    groups=defaultdict(list)
    for c in f:
        groups[find(abs(c[0]))].append(c)
    return [tuple(c) for c in groups.values()]

class Circuit:
    def __init__(self):
        self.nodes=[('zero',0,0),('one',0,0)]
        self.idx={}
        self.memo={}
        self.work=Counter()
    def node(self,op,a,b=0):
        if op=='*':
            if not a or not b: return 0
            if a==1 or b==1: return b if a==1 else a
        if op=='+' and (not a or not b):
            return a or b
        if op!='lit' and a>b: a,b=b,a
        k=op,a,b
        if k not in self.idx:
            if len(self.nodes)>=100000: raise Limit('nodes')
            self.idx[k]=len(self.nodes)
            self.nodes.append(k)
        return self.idx[k]
    def lit(self,v):
        return self.node('lit',v)
    def both(self,v):
        return self.node('+',self.lit(-v),self.lit(v))
    def product(self,items):
        items=list(items)
        if not items: return 1
        while len(items)>1:
            items=[self.node('*',items[i],items[i+1]) if i+1<len(items) else items[i]
                   for i in range(0,len(items),2)]
        return items[0]
    def restrict(self,f,units):
        out=set()
        for c in f:
            if self.work['restriction_slots']+len(c)>2000000: raise Limit('scans')
            self.work['restriction_slots']+=len(c)
            if any(v in units for v in c): continue
            r=tuple(v for v in c if -v not in units)
            if not r: return None
            out.add(r)
        return tuple(sorted(out))
    def condition(self,f,units):
        remaining=support(f)
        factors=[]
        while units:
            if any(-v in units for v in units): return 0
            factors.extend(self.lit(v) for v in sorted(units))
            remaining.difference_update(map(abs,units))
            f=self.restrict(f,units)
            if f is None: return 0
            units={c[0] for c in f if len(c)==1}
            self.work['propagated']+=len(units)
        factors.extend(self.both(v) for v in sorted(remaining-support(f)))
        factors.append(self.compile(f))
        return self.product(factors)
    def compile(self,f):
        if not f: return 1
        if f in self.memo:
            self.work['hits']+=1
            return self.memo[f]
        weight=sum(map(len,f))
        if self.work['residuals']>=30000 or self.work['stored']+weight>3000000: raise Limit('memo')
        self.work.update(residuals=1,stored=weight)
        parts=split(f)
        if len(parts)>1:
            self.work['splits']+=1
            out=self.product(self.compile(g) for g in parts)
        else:
            freq=Counter(abs(v) for c in f for v in c)
            x=max(freq,key=lambda v:(freq[v],-v))
            self.work['branches']+=1
            out=self.node('+',self.condition(f,{-x}),self.condition(f,{x}))
        self.memo[f]=out
        return out

# (count, signed gain, negative mask). Zero count has no witness.
zero=(0,0,0)
one=(1,0,0)
def plus(a,b):
    if not a[0]: return b
    if not b[0]: return a
    return (a[0]+b[0],*max(a[1:],b[1:]))
def times(a,b):
    if not a[0] or not b[0]: return zero
    return tuple([a[0]*b[0],a[1]+b[1],a[2]+b[2]])
def leaf(v,gains):
    return (1,gains[v-1],-(1<<(v-1))) if v>0 else one

def evaluate(c,root,gains):
    nodes=c.nodes
    parents=defaultdict(list)
    todo=[root]
    live=set()
    while todo:
        k=todo.pop()
        if k in live: continue
        live.add(k)
        op,i,j=nodes[k]
        if op in ('*','+'):
            todo.extend((i,j))
            parents[i].append(k)
            parents[j].append(k)
    val={0:zero,1:one}
    order=sorted(live)
    leaves={}
    for k in order:
        op,i,j=nodes[k]
        if op=='lit':
            val[k]=leaf(i,gains)
            leaves[i]=k
        if op in ('*','+'):
            val[k]=(times if op=='*' else plus)(val[i],val[j])
            c.work['forward']+=1
    outer={root:one}
    answers={}
    for k in reversed(order):
        op,i,j=nodes[k]
        if op=='lit':
            answers[i]=times(outer[k],val[k])
            c.work['reverse']+=1
        if op not in ('*','+'): continue
        for a,b in ((i,j),(j,i)):
            msg=outer[k]
            if op=='*':
                msg=times(msg,val[b])
                c.work['reverse']+=1
            if a in outer:
                msg=plus(outer[a],msg)
                c.work['reverse']+=1
            outer[a]=msg
    # Recompute only the effect of excluding the winning literal.
    for x in sorted(set(map(abs,leaves))):
        v=x if (-val[root][2]) & (1<<(x-1)) else -x
        changed={leaves[v]:zero}
        todo=[leaves[v]]
        while todo:
            k=todo.pop()
            for a in parents[k]:
                if a not in changed:
                    changed[a]=None
                    todo.append(a)
        for k in sorted(changed):
            op,i,j=nodes[k]
            if op=='lit': continue
            if c.work['update']>=9999999: raise Limit('baseline')
            changed[k]=(times if op=='*' else plus)(changed.get(i,val[i]),changed.get(j,val[j]))
            c.work['update']+=1
        opposite=changed[root]
        c.work['update']+=1
        assert opposite==answers.get(-v,zero)
        assert (val[root][0]-opposite[0],*val[root][1:])==answers[v]
    return val[root],answers

def solve(f,gains,c):
    root=c.compile(f)
    main,ans=evaluate(c,root,gains)
    constrained=support(f)
    free=[v for v in range(1,len(gains)+1) if v not in constrained]
    tail=one
    for x in free:
        tail=times(tail,plus(one,leaf(x,gains)))
    out=times(main,tail)
    full={}
    for x in range(1,len(gains)+1):
        for v in (x,-x):
            if x in constrained:
                full[v]=times(ans.get(v,zero),tail)
            else:
                chosen=gains[x-1]>0
                delta=int(v>0)-int(chosen)
                full[v]=(out[0]//2,out[1]+delta*gains[x-1],out[2]-(delta<<(x-1))) if out[0] else zero
        assert plus(full[x],full[-x])==out
    return out,full
