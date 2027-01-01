from collections import Counter
from lift_front import restrict,reachable,components,add,ZERO
from compile704 import beats
from order_blocks import Work
from attached_rules import TRUE
from repair_rules import holds

class Node:
    def __init__(self,w,children,kind,flag=0,fee=ZERO,delta=0):
        w.charge('nodes',1,150000)
        w.charge('arcs',len(children),400000)
        self.children,self.kind=children,kind
        self.fee,self.delta,self.flag=fee,delta,flag
        self.live=self.common=flag
        if kind=='or':self.common=children[0].common
        for ch in children:
            if kind=='or':self.common&=ch.common
            else:
                assert not self.live&ch.live
                self.common|=ch.common
            self.live|=ch.live
        self.cache={}
    def get(self,x,w):
        k=x&self.live&~self.common
        w.charge('probe',1)
        if k not in self.cache:
            w.charge('entries',1,2000000)
            value=self.compute(k|self.common,w)
            w.charge('items',len(value),2000000)
            self.cache[k]=value
        value=self.cache[k]
        inc=(self.common&~x).bit_count()
        w.charge('emit',len(value))
        if inc:return {((p+inc,b,f),d) for (p,b,f),d in value}
        return value
    def compute(self,x,w):
        if self.kind=='leaf':return {(ZERO,0)}
        if self.kind=='shift':
            return {(add(c,self.fee),self.delta|d) for c,d in self.children[0].get(x,w)}
        if self.kind=='or':return reduce(set().union(*(ch.get(x,w) for ch in self.children)),w)
        ans=None
        for ch in self.children:
            nxt=ch.get(x,w)
            if ans is None:
                ans=nxt
                continue
            w.charge('cross',len(ans)*len(nxt),2000000)
            ans=reduce({(add(a,b),u|v) for a,u in ans for b,v in nxt},w)
        return ans

def reduce(items,w):
    costs={c for c,d in items}
    if len(costs)>1:
        w.charge('pareto',len(costs)**2)
        ok={c for c in costs if not any(beats(t,c) for t in costs)}
        items={(c,d) for c,d in items if c in ok}
    if len(items)>512:raise OverflowError("effects")
    return items

def encode(model,chunks,prices):
    bits={p:1<<j for j,p in enumerate(sorted({p for p,q,n in chunks}))}
    occ={}
    for j,(p,q,n) in enumerate(chunks):
        terms=set(q)-{TRUE}
        if not terms or -TRUE in terms or any(-t in terms for t in terms):continue
        flag=frozenset(-abs(t) if holds(model,t) else abs(t) for t in terms)
        occ[p,flag]=occ.get((p,flag),0)|(1<<j)
    names=sorted({p for p,q in occ})
    first=max(model)+1
    paths={j:bits[p] for j,p in enumerate(names,first)}
    effect=dict(enumerate(occ.values(),first+len(paths)))
    assert set(paths)=={i for i,c in prices.items() if c[0]}
    assert set(effect)=={i for i,c in prices.items() if c[1]}
    return paths,effect

def compile_dag(rows,prices,model,chunks,w):
    paths,effect=encode(model,chunks,prices)
    unit=Node(w,[],'leaf')
    memo={}
    def assign(current,pins,depth):
        if depth>400:raise OverflowError("depth")
        z=restrict(current,pins,w)
        if z is None:return None
        fixed,residual=z
        child=visit(reachable(residual,w),depth+1)
        if not fixed or not child:return child
        flag=delta=0
        fee=ZERO
        for i in fixed:
            if i in paths:flag|=paths[i]
            else:fee=add(fee,prices[i])
            delta|=effect.get(i,0)
        return Node(w,[child],'shift',flag,fee,delta)
    def visit(current,depth):
        if current not in memo:
            w.charge("states",1,150000)
            w.charge("cells",sum(map(len,current)),2000000)
            memo[current]=branch(current,depth)
        return memo[current]
    def branch(current,depth):
        wrong=[row for row in current if min(row)>0]
        if not wrong:return unit
        parts=list(components(current,w))
        if len(parts)>1:
            children=[visit(part,depth+1) for part in parts]
            return Node(w,children,'and') if all(children) else None
        clause=min(wrong,key=lambda row:(len(row),sorted(row)))
        freq=Counter(i for row in wrong for i in row)
        pivot=min(clause,key=lambda i:(-freq[i],i))
        children=[z for t in (pivot,-pivot) if (z:=assign(current,{t},depth))]
        if not children:return None
        if len(children)==1:return children[0]
        return Node(w,children,'or')
    if frozenset() in rows:return None
    rows=reachable(rows,w)
    return assign(rows,{t for row in rows if len(row)==1 for t in row},0)
