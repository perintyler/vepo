from collections import Counter
from pathlib import Path
from itertools import product
import json
from effect_spectrum import Budget
from effect_consensus import bounded
from nearest_reduce import graded_order

INF=10**9
E=Path(__file__).parent

def linear(signs,on,eqs):
    for row,b in eqs:
        co=Counter()
        for j,v in row.items():
            if j in on:b-=v
            elif j in signs:
                s=signs[j]
                if s<0:b-=v
                co[abs(s)]+=v if s>0 else -v
        yield {i:v for i,v in co.items() if v},b

def solve(signs,on,eqs,offset,terms,w):
    vs=set(map(abs,signs.values()))
    tables=list(terms)
    long=[]
    for co,b in linear(signs,on,eqs):
        if not co:
            if b:return {}
        elif len(co)<=6:
            scope=sorted(co)
            w.charge('clauses',(1<<len(scope))*len(scope))
            t=[0 if sum(co[i] for j,i in enumerate(scope) if m>>j&1)==b else INF
               for m in range(1<<len(scope))]
            tables.append((scope,t))
        else:long.append((co,b))
    seq=graded_order([s for s,t in tables],set(),{i:i for i in vs},w)
    rank={v:i for i,v in enumerate(seq)}
    bins=[[] for _ in range(len(vs)+1)]
    k=len(long)
    zero=(0,)*(k+1)
    goal=tuple(b for co,b in long)
    def insert(t,key,n):
        if key not in t:
            if len(t)>=250000:raise OverflowError("frontier")
            w.charge("entries",1,2000000)
        t[key]=bounded(t.get(key,0)+n)
    def combine(a,b):
        if not a or not b:return {}
        if len(a)==1 and a.get(zero)==1:return b
        if len(b)==1 and b.get(zero)==1:return a
        w.charge('combine',(k+1)*len(a)*len(b))
        out={}
        for x,m in a.items():
            for y,n in b.items():insert(out,tuple(i+j for i,j in zip(x,y)),m*n)
        return out
    def put(scope,t):
        w.charge('live',1,200000)
        bins[min((rank[i] for i in scope),default=len(vs))].append((scope,t))
    def size(n):
        w["arity"]=max(w["arity"],n)
        if n>16:raise OverflowError("arity")
        w.charge("alloc",1<<n,2000000)
        return 1<<n
    for scope,raw in tables:
        assert size(len(scope))==len(raw)
        tab=[]
        for c in raw:
            cell={}
            if c<INF:insert(cell,(c,)+(0,)*k,1)
            tab.append(cell)
        put(scope,tab)
    for i in seq:
        parts=bins[rank[i]]
        scope=sorted({x for ids,t in parts for x in ids}-{i})
        full=[i]+scope
        n=size(len(full))
        lookup=[([full.index(x) for x in ids],t) for ids,t in parts]
        w.charge('lookups',n*(1+sum(len(p)+1 for p,t in lookup)))
        tab=[{} for _ in range(n//2)]
        keep=(0,)+tuple(co.get(i,0) for co,b in long)
        for m in range(n):
            acc={keep if m&1 else zero:1}
            for pos,t in lookup:
                acc=combine(acc,t[sum(((m>>a)&1)<<j for j,a in enumerate(pos))])
                if not acc:break
            for vec,mult in acc.items():insert(tab[m//2],vec,mult)
        bins[rank[i]]=[]
        put(scope,tab)
    factors=[t[0] for _,t in bins[-1]]
    if not all(factors):return {}
    def span(f):
        return [(min(a),max(a)) for a in zip(*f)][1:]
    factors.sort(key=lambda f:(-sum(h-l for l,h in span(f)),len(f)))
    low=[0]*k
    high=low.copy()
    for f in factors:
        for j,(l,h) in enumerate(span(f)):low[j]+=l;high[j]+=h
    root={zero:1}
    for f in factors:
        for j,(l,h) in enumerate(span(f)):low[j]-=l;high[j]-=h
        nextrow=combine(root,f)
        w.charge('prune',len(nextrow)*(k+1))
        root={v:n for v,n in nextrow.items()
              if all(l<=t-x<=h for l,x,t,h in zip(low,v[1:],goal,high))}
    return {v[0]+offset:n for v,n in root.items() if v[1:]==goal}

def read(path):
    return [json.loads(l) for l in (E.parent/path).read_text().splitlines()]
def trial(o):
    def match(path):
        return next(x for x in read(path) if x['key']==o['key'] and x['price']==o['price'])
    r=match('transfer806/panel.log')
    c=match('induced808/run.log')
    w=Budget()
    d=r['d']
    out=dict(key=r['key'],price=r['price'],d=d,n=r['n'],joint=c['joint'],work=w)
    try:
        hist=solve({int(i):v for i,v in o['signs'].items()},set(o['on']),
                   [({int(i):v for i,v in row.items()},b) for row,b in r['eqs']],
                   o['offset'],o['terms'],w)
        assert hist[d]==r['n']
        assert sum(hist.values())<=c['joint']
        out.update(hist=hist,impossible=c['joint']-sum(hist.values()),
                   below=sum(n for j,n in hist.items() if j<d),above=sum(n for j,n in hist.items() if j>d))
    except OverflowError as e:out['unknown']=str(e)
    print(json.dumps(out,sort_keys=True))
if __name__=='__main__':
    for o in read('hidden809/panel.log'):
        if o['pairs'] and 'terms' in o:trial(o)

