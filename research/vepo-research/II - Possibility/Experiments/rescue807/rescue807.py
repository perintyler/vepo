from pairs805 import components, Budget, bounded
from collections import Counter,defaultdict
from itertools import product
from math import comb
from pathlib import Path
import json
E=Path(__file__).parent

def propagate(group,clauses,w):
    index={i:k for k,i in enumerate(group)}
    neighbors=[[0,0] for _ in range(2*len(group))]
    for i,s,j,t in clauses:
        if i in index:
            neighbors[2*index[i]+s][1-t]|=1<<index[j]
            neighbors[2*index[j]+t][1-s]|=1<<index[i]
    mask=(1<<len(group))-1
    queue=[(0,0)]
    steps=leaves=0
    while queue:
        zero,one=queue.pop()
        steps+=1
        if steps>1000000:raise OverflowError("branch")
        w.charge("branches",1)
        free=mask&~(zero|one)
        if not free:
            leaves+=1
            if leaves>2**18:raise OverflowError("models")
            w.charge("models",1)
            yield one
            continue
        bit=free&-free
        for value in (0,1):
            known=[zero,one]
            todo=[0,0];todo[value]=bit
            while any(todo):
                s=int(bool(todo[1]))
                b=todo[s]&-todo[s]
                todo[s]-=b
                if known[1-s]&b:break
                if known[s]&b:continue
                known[s]|=b
                w.charge("propagation",1)
                a,c=neighbors[2*(b.bit_length()-1)+s]
                todo[0]|=a&~known[0]
                todo[1]|=c&~known[1]
            else:queue.append(known)
def tables(ids,eqs,clauses,w):
    cols={i:tuple(row.get(i,0) for row,_ in eqs) for i in ids}
    alone=Counter()
    for group in components(ids,clauses):
        if len(group)==1:
            alone[cols[group[0]]]+=1
            continue
        elif len(group)>512:raise OverflowError("var")
        w.charge("scan",len(clauses))
        tab=Counter()
        for mask in propagate(group,clauses,w):
            w.charge("live",1)
            w.charge("cols",len(group)+mask.bit_count()*len(eqs))
            key=[0]*len(eqs)
            while mask:
                bit=mask&-mask;mask-=bit
                for j,v in enumerate(cols[group[bit.bit_length()-1]]):key[j]+=v
            tab[tuple(key)]+=1
        yield tab
    for col,k in alone.items():
        tab=Counter()
        for i in range(k+1):tab[tuple(v*i for v in col)]+=comb(k,i)
        yield tab

def reduce_tables(tabs,target,w):
    base=1
    rows=[]
    for tab in tabs:
        v=min(tab)
        target=[a-b for a,b in zip(target,v)]
        if len(tab)==1:
            base=bounded(base*tab[v])
            continue
        rows.append({tuple(a-b for a,b in zip(key,v)):cnt for key,cnt in tab.items()})
    areas=[set(j for vec in t for j,n in enumerate(vec) if n) for t in rows]
    active=set().union(*areas)
    if any(n and j not in active for j,n in enumerate(target)):return 0
    w.charge("effective",len(active))
    seen=set()
    for i in range(len(rows)):
        if i in seen:continue
        eq=areas[i].copy();group=[i];seen.add(i)
        changed=True
        while changed:
            changed=False
            for j,a in enumerate(areas):
                if j not in seen and a&eq:
                    eq|=a
                    group.append(j);seen.add(j)
                    changed=True
        ix=sorted(eq)
        subtabs=[{tuple(key[k] for k in ix):v for key,v in rows[j].items()} for j in group]
        w.charge("pieces",1)
        base=bounded(base*convolve(subtabs,tuple(target[k] for k in ix),w))
    return base

def convolve(tables0,target,w):
    def bounds(tab):
        return [(min(v),max(v)) for v in zip(*tab)]
    rest=[(t,{j for j,(l,h) in enumerate(bounds(t)) if l!=h}) for t in tables0]
    todo=Counter(j for _,s in rest for j in s)
    used=set()
    tables0=[]
    while rest:
        w.charge('order',len(rest)*(1+len(target)))
        i=min(range(len(rest)),key=lambda i:(len(rest[i][1]-used)-sum(todo[j]==1 for j in rest[i][1]),len(rest[i][0]),i))
        row,scope=rest.pop(i)
        todo.subtract(scope)
        used.update(scope)
        tables0.append(row)
    low=[0]*len(target)
    high=low.copy()
    for tab in tables0:
        for i,(l,h) in enumerate(bounds(tab)):
            low[i]+=l;high[i]+=h
    dp={target:1}
    for tab in tables0:
        w.charge("live",1)
        for i,(l,h) in enumerate(bounds(tab)):
            low[i]-=l;high[i]-=h
        nxt={}
        w.charge("dot",len(dp)*len(tab)*(1+len(target)))
        for vec,m in tab.items():
            for rem,n in dp.items():
                key=tuple(a-b for a,b in zip(rem,vec))
                if all(l<=v<=h for l,v,h in zip(low,key,high)):
                    if key not in nxt:
                        if len(nxt)>=250000:raise OverflowError("frontier")
                        w.charge("dp",1,2000000)
                    nxt[key]=bounded(nxt.get(key,0)+n*m)
        dp=nxt
    return dp.get((0,)*len(target),0)

def solve(ids,eqs,clauses,w):
    tab=list(tables(ids,eqs,clauses,w))
    if not all(tab):return 0,0
    binary=1
    for t in tab:binary=bounded(binary*sum(t.values()))
    return binary,reduce_tables(tab,[b for _,b in eqs],w)

def aliases(eqs):
    out=set()
    for co,b in eqs:
        if len(co)==2:
            i,j=sorted(co)
            for s,t in product([0,1],repeat=2):
                if s*co[i]+t*co[j]!=b:out.add((i,s,j,t))
    return sorted(out)

if __name__=='__main__':
    for line in (E/'../transfer806/panel.log').read_text().splitlines():
        r=json.loads(line)
        if 'clauses' not in r:continue
        ids=r['labels']
        eqs=[({int(i):v for i,v in row.items()},b) for row,b in r['eqs']]
        out={k:r[k] for k in ('key','price','n')}
        for arm,cs in [('joint',r['clauses']),('affine',aliases(eqs))]:
            w=Budget()
            try:
                b,h=solve(ids,eqs,cs,w)
                if arm=='joint':
                    assert b==r.get('binary',b) and h==r.get('combined',h)
                    out['binary']=b
                else:assert h==r.get('hull',h)
                assert h>=r['n']
                out[arm]=h
            except OverflowError as e:out[arm+'error']=str(e)
            out[arm+'work']=w
        print(json.dumps(out,sort_keys=True))
