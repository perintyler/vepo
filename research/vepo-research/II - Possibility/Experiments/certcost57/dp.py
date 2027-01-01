from collections import Counter,defaultdict
from functools import cache
from menus import bits,price,size,valid

def optimize(dom,boxes,costs,paid,w,window=20,Q=64):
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
        for c,q,n,x in items:
            if q>Q: continue
            if (c,q) not in best or best[c,q][0]<n: best[c,q]=n,x
            if len(best)>50000: raise OverflowError('batch')
        if not best: return ()
        low=min(best)[0]
        out=[]
        seen=[0]*(Q+1)
        for c,q in sorted(best):
            if c>low+window: break
            v,x=best[c,q]
            if seen[q]<v:
                out.append((c,q,v,x))
                for j in range(q,Q+1):
                    if seen[j]>=v: break
                    seen[j]=v
        limit('retained',len(out),200000)
        w['peak']=max(w['peak'],len(out))
        return tuple(out)
    def join(a,b):
        limit('pairs',len(a)*len(b),4000000)
        return trim((i+j,k+l,x*y,u|v) for i,k,x,u in a for j,l,y,v in b)
    def local(p,m,scope):
        # A local hit union may be an upper bound. The exact hit set is included.
        hits={b:sum(1<<i for i,s in enumerate(scope) if s&b) for b in bits(m)}
        unions={0}
        for h in sorted(set(hits.values())):
            limit('profiles',len(unions),200000)
            unions|={v|h for v in unions}
        result={}
        for u in sorted(unions):
            free=fresh=0
            rec=[]
            for c,b in sorted((costs[p][b.bit_length()-1],b) for b,h in hits.items() if not h&~u):
                if paid[p]&b: fresh|=b
                else: free|=b
                x=free
                if x: rec.append((c,0,x.bit_count(),x<<offset[p]))
                for j,z in enumerate(bits(fresh),1):
                    x|=z
                    rec.append((c,j,x.bit_count(),x<<offset[p]))
            limit('profiles',len(rec),200000)
            if rec: result[u]=trim(rec)
        return result
    @cache
    def solve(items,constraints):
        limit('states',1,20000)
        d=dict(items)
        while True:
            remain=set()
            changed=False
            for box in constraints:
                limit('visits',len(box),2000000)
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
        out=((0,0,1,0),)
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
            if len(results)>50000: raise OverflowError("branches")
        return join(out,trim(results))

    frontier=solve(tuple(sorted(dom.items())),tuple(sorted(boxes)))
    w['hits']=solve.cache_info().hits
    solve.cache_clear()
    return [(c,q,v,{p:(x>>offset[p])&dom[p] for p in dom}) for c,q,v,x in frontier]

def charge(d,paid):
    return sum((m&paid[p]).bit_count() for p,m in d.items())

def verify(F,paid,costs,boxes):
    for c,q,v,d in F:
        assert all(d.values()) and valid(d,boxes) and (price(d,costs),charge(d,paid),size(d))==(c,q,v)
