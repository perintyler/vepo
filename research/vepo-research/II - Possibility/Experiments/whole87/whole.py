from collections import Counter,defaultdict,deque
from unittest.mock import patch
from pathlib import Path
from random import Random
from functools import reduce
from operator import or_
import json,sys
from source import fetch,pins
import trace_model as tm
from products import bits
base=Path(__file__).resolve().parent.parent

def frames(roots):
    hold=(base/'search14/pins.txt').read_text().splitlines()
    for tag,i,j in [('021',0,2),('604',6,0),('513',5,1),('615',6,1),('402',4,0)]:
        root,folder,refs=(roots[0],'obligations11',pins) if tag=='021' else (roots[1],'search14',hold)
        index=json.loads((base/folder/'sources.json').read_bytes())
        a,b=(fetch(index,root,refs[x]) for x in (i,j))
        files={p:list(dict.fromkeys([a.get(p,b''),b.get(p,b'')])) for p in sorted(a.keys()|b.keys())}
        yield tag,refs[i],refs[j],files

def parse(files):
    chunks=[{}]
    for p,v in files.items():
        if sum(map(len,chunks[-1].values()))+len(v)>318:chunks.append({})
        chunks[-1][p]=v
    records=[]
    for c in chunks:
        w=Counter()
        with patch.object(tm,'compile_rows',lambda f,r:records.extend(r)):
            tm.observe(c,w)
        print('chunk',sum(map(len,c.values())),dict(w),flush=True)
    return tm.compile_rows(files,records)

def select(ids,rows,unique):
    if not unique:return rows
    good=sum(n for n,t in rows.items() if len(t)==1 and all(len(a)<=1 for a,b in next(iter(t.values()))))
    return {n:{p:[(bag,e&good) for bag,e in v] for p,v in parts.items()} for n,parts in rows.items() if n&good}

def masks(rows,var):
    return {n:sum(var[p] for p,v in tab.items() if v[0][0]!=v[-1][0]) for n,tab in rows.items()}

def reach(edges,m,w):
    parents=defaultdict(list)
    for n,x in edges.items():
        for b in bits(x):parents[b].append(n)
    out=m.copy()
    q=deque(n for n,v in m.items() if v)
    queued=sum(q)
    while q:
        n=q.popleft()
        queued^=n
        w['visits']+=len(parents[n])
        assert w['visits']<=100000000
        for p in parents[n]:
            if out[n]&~out[p]:
                out[p]|=out[n]
                if not p&queued:q.append(p);queued|=p
    return out

def maximal(scopes):
    result=[]
    for s in sorted(set(scopes),key=lambda x:(-x.bit_count(),x)):
        if not any(s&~t==0 for t in result):result.append(s)
    return result

def add(base,x,w):
    while x:
        w['pivot']+=1
        if w['pivot']>100000000:raise OverflowError
        j=x.bit_length()-1
        if j not in base:return j,x
        x^=base[j]

def verify(cols,scopes,w):
    for s in scopes:
        basis={}
        for v in bits(s):
            j,x=add(basis,cols[v],w)
            basis[j]=x

def design(scopes,w,rng):
    top=maximal(scopes)
    incidence=defaultdict(list)
    for i,s in enumerate(top):
        for v in bits(s):incidence[v].append(i)
    order=sorted(incidence,key=lambda v:(-max(top[i].bit_count() for i in incidence[v]),-len(incidence[v]),v))
    width=max(map(int.bit_count,top))
    for d in range(width,min(width+6,len(order))+1):
        for rep in range(4):
            bases=[{} for s in top]
            cols={}
            for i,v in enumerate(order):
                for j in range(96):
                    x=(1<<i) if i<d else rng.getrandbits(d)
                    changes=[]
                    for r in incidence[v]:
                        c=add(bases[r],x,w)
                        if not c:break
                        changes.append((r,c))
                    else:
                        cols[v]=x
                        for r,(p,y) in changes:bases[r][p]=y
                        break
                else:break
            else:
                verify(cols,top,w)
                return [d,len(top),width],cols
    cols={v:1<<i for i,v in enumerate(order)}
    verify(cols,top,w)
    return [len(order),len(top),width],cols

def evaluate(rows,var,w,rng):
    m=masks(rows,var)
    lo,hi=[reach(tm.graph(rows,possible),m,w) for possible in (False,True)]
    endpoints=[]
    for i in [0,-1]:
        e={n:reduce(or_,(v[i][1] for v in t.values()),0) for n,t in rows.items()}
        end=reach(e,m,w)
        assert all(not lo[n]&~end[n] and not end[n]&~hi[n] for n in rows)
        endpoints.append(max(map(int.bit_count,end.values())))
    print('roots',len(rows),'equal',sum(lo[n]==hi[n] for n in rows),'widths',len(set(lo.values())),len(set(hi.values())),'endpoints',endpoints,'all',reduce(or_,m.values(),0).bit_count())
    out={}
    for k in [0,len(rows)//10]:
        # lower via any common subset supported by k+1 roots
        counts=Counter(lo.values())
        bound=max([0]+[s.bit_count() for s in counts if sum(v for t,v in counts.items() if not s&~t)>k])
        selected=sorted(hi.values(),key=lambda s:(-s.bit_count(),s))[k:]
        (d,t,wmax),cols=design(selected,w,rng)
        assert d>=wmax>=bound
        # 2^w * (w+ceil(log2 t)+1) random rows give union bound strictly below 1.
        random_exponent=wmax+(wmax+(t-1).bit_length()).bit_length()
        print('k',k,'mandatory',bound,'possible',wmax,'linear',d,'maximal',t,'iid',random_exponent)
        out[k]=[bound,d,cols]
    return out,lo,hi,m

if __name__=='__main__':
    count=0
    for tag,a,b,files in frames(sys.argv[1:3]):
        var={p:1<<i for i,p in enumerate(p for p,v in files.items() if len(v)==2)}
        count+=sum(map(len,files.values()))
        assert count<=2100
        print(tag,a,b,'paths',len(files),'bits',len(var),flush=True)
        ids,allrows=parse(files)
        w=Counter()
        for unique in [False,True]:
            rows=select(ids,allrows,unique)
            results,lo,hi,m=evaluate(rows,var,w,Random(8700+int(tag)+unique))
            dest=Path(sys.argv[3],tag+('U' if unique else 'B')+'.json')
            name={v:n.decode() for n,v in ids.items()}
            dest.write_text(json.dumps([results,[[name[n],m[n],lo[n],hi[n]] for n in rows],var]))
            print('cumulative',dict(w),flush=True)
