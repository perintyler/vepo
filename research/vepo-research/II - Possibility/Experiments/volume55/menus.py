from collections import Counter,defaultdict
from functools import cache
import math
def bits(x):
    while x:
        b=x&-x
        yield b
        x-=b

def volume(dom,boxes,costs,w):
    offset={}
    pos=0
    for p in sorted(dom):
        offset[p]=pos
        pos+=len(costs[p])
    assert pos<=600
    def limit(key,n,cap):
        w[key]+=n
        if w[key]>cap: raise OverflowError(key)
    def trim(items):
        best={}
        for c,n,x in items:
            if c not in best or best[c][0]<n: best[c]=n,x
        if not best: return ()
        out=[]
        for c in sorted(best):
            n,x=best[c]
            if not out or n>out[-1][1]: out.append((c,n,x))
        out=[a for a in out if a[0]<=out[0][0]+32 or a==out[-1]]
        limit('retained',len(out),300000)
        return tuple(out)
    def join(a,b):
        limit('pairs',len(a)*len(b),5000000)
        return trim((i+j,x*y,u|v) for i,x,u in a for j,y,v in b)
    def local(p,m,scope):
        active={0:0}
        records=defaultdict(list)
        for price,b in sorted((costs[p][b.bit_length()-1],b) for b in bits(m)):
            hit=sum(1<<i for i,s in enumerate(scope) if s&b)
            limit('profiles',len(active),500000)
            for u,x in tuple(active.items()):
                k=u|hit
                active[k]=active.get(k,0)|x|b
                mask=active[k]
                records[k].append((price,mask.bit_count(),mask<<offset[p]))
        return {k:trim(r) for k,r in records.items()}
    @cache
    def solve(items,constraints):
        limit('states',1,50000)
        d=dict(items)
        while True:
            remain=set()
            changed=False
            for box in constraints:
                limit('visits',len(box),4000000)
                if any(not d[p]&s for p,s in box): continue
                rest=tuple((p,d[p]&s) for p,s in box if d[p]&~s)
                if not rest: return ()
                if len(rest)==1:
                    p,s=rest[0]
                    d[p]&=~s
                    changed=True
                else: remain.add(rest)
            constraints=tuple(sorted(remain))
            if not changed: break
        graph=defaultdict(set)
        freq=Counter()
        for box in constraints:
            for p,s in box:
                graph[p].update(q for q,_ in box)
                freq[p]+=1
        out=((0,1,0),)
        for p in list(d):
            if p not in graph: out=join(out,local(p,d.pop(p),[])[0])
        if not d: return out
        remain=set(d)
        parts=[]
        while remain:
            todo=[min(remain)]
            part=set()
            while todo:
                p=todo.pop()
                if p not in remain: continue
                remain.remove(p)
                part.add(p)
                todo.extend(graph[p]&remain)
            parts.append(part)
        if len(parts)>1:
            for part in parts:
                out=join(out,solve(tuple((p,d[p]) for p in sorted(part)),tuple(b for b in constraints if b[0][0] in part)))
            return out
        p=min(d,key=lambda v:(-freq[v],d[v].bit_count(),v))
        scope=[]
        others=[]
        projections=[]
        for box in constraints:
            pred=dict(box)
            if p not in pred: others.append(box)
            else:
                scope.append(pred.pop(p))
                projections.append(tuple(pred.items()))
        options=local(p,d.pop(p),scope)
        w['branches']+=1
        w['max_options']=max(w['max_options'],len(options))
        results=[]
        for u,front in options.items():
            rest=tuple(sorted(set(others)|{v for i,v in enumerate(projections) if u>>i&1}))
            child=solve(tuple(sorted(d.items())),rest)
            results.extend(join(front,child))
        return join(out,trim(results))

    frontier=solve(tuple(sorted(dom.items())),tuple(sorted(boxes)))
    w['hits']=solve.cache_info().hits
    solve.cache_clear()
    return [(i,n,{p:(x>>offset[p])&dom[p] for p in dom}) for i,n,x in frontier]

def price(menu,costs):
    return sum(max(costs[p][b.bit_length()-1] for b in bits(m)) for p,m in menu.items())

def valid(menu,boxes):
    return all(any(not menu[p]&s for p,s in box) for box in boxes)

def size(menu):
    return math.prod(x.bit_count() for x in menu.values())

def grow(start,boxes,dom,costs,budgets):
    cur={p:x&-x for p,x in start.items()}
    incident=defaultdict(list)
    for box in boxes:
        for p,s in box: incident[p].append(box)
    def extra(p,m):
        return max(costs[p][b.bit_length()-1] for b in bits(m))
    ranking=[]
    for p,u in dom.items():
        for b in bits(u&~cur[p]):
            ranking.append((costs[p][b.bit_length()-1],p,b))
    score=price(cur,costs)
    result=[]
    while True:
        todo=[]
        for c,p,b in ranking:
            if cur[p]&b: continue
            inc=max(0,c-extra(p,cur[p]))
            todo.append((inc*cur[p].bit_count(),inc,p,b))
        for _,inc,p,b in sorted(todo):
            cur[p]|=b
            if valid(cur,incident[p]):
                score+=inc
                break
            cur[p]^=b
        else: break
        result.append((score,size(cur)))
    return [max([1]+[v for s,v in result if s<=i]) for i in budgets]
