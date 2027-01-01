from balance812 import *
from nearest_reduce import graded_order
from pathlib import Path
E=Path(__file__).parent

def resolve(simple,hidden,w):
    rows=set(simple)
    for i in hidden:
        w.charge("scan813",len(rows))
        left=[c for c in rows if i in c]
        right=[c for c in rows if -i in c]
        rows.difference_update(left,right)
        w.charge('live',1,200000)
        w.charge('resolved',len(left)*len(right),200000)
        for c in left:
            for d in right:
                w.charge('literals813',len(c)+len(d))
                r=(c|d)-{i,-i}
                if not any(-t in r for t in r):rows.add(r)
    return rows

def aliases(signs,ids):
    alias={}
    for j in sorted(ids):
        s=signs[j]
        alias.setdefault(s,j+1)
        alias.setdefault(-s,-(j+1))
    return alias

def clauses(args,r,w):
    active=set(r['active'])
    ids=set(r['labels'])
    rows,pay,flags=formula(*args,w)
    index={j:i for i,j in flags.items()}
    extra={frozenset([i if j in active else -i]) for i,j in flags.items() if j not in ids}
    for i,s,j,t in r['clauses']:
        extra.add(frozenset([index[i]*(-1 if s else 1),index[j]*(-1 if t else 1)]))
    simple,visible,fixed,expand=reduce_formula(rows|extra,set(flags),w)
    cost=Counter(expand[i] for i in pay if i in expand)
    offset=len(pay&fixed)
    signs={j:expand[i] for i,j in flags.items() if i in expand}
    on={j for i,j in flags.items() if i in fixed}
    assert set(signs)==ids
    alias=aliases(signs,ids)
    seq=graded_order(simple,visible,expand,w)
    residual=resolve(simple,[i for i in seq if i not in visible],w)
    return sorted([sorted(alias[i] for i in c) for c in residual if len(c)>2],key=lambda c:(-len(c),c))

def gate(lits,z):
    return [[-z,t] for t in lits]+[[z]+[-t for t in lits]]

def fee(r):
    h=next(h for h in read('hidden809/panel.log') if h['key']==r['key'] and h['price']==r['price'] and h['pairs'])
    alias=aliases({int(j):s for j,s in h['signs'].items()},r['labels'])
    z=max(r['labels'])+1
    co=Counter()
    target=r['d']-h['offset']
    gates=[]
    for scope,t in h['terms']:
        freq=Counter(v for v in t if v<INF)
        v=freq.most_common(1)[0][0]
        target-=v
        for m,n in enumerate(t):
            if n>=INF or v==n:continue
            lits=[alias[i if (m>>j)&1 else -i] for j,i in enumerate(scope)]
            if len(lits)==1:
                p=lits[0]
                co[abs(p)-1]+=(n-v)*(1 if p>0 else -1)
                if p<0:target-=n-v
            else:
                gates.extend(gate(lits,z+1))
                co[z]=n-v
                z+=1
    return list(range(max(r['labels'])+1,z)),gates,(dict(co),target)

def count(r,extra,w,aux=(),charges=()):
    eqs=[({int(i):v for i,v in row.items()},b) for row,b in r['eqs']]+list(charges)
    ids=set(r['labels'])|set(aux)
    rows={frozenset([(i+1)*(-1 if s else 1),(j+1)*(-1 if t else 1)]) for i,s,j,t in r['clauses']}
    rows.update(map(frozenset,extra))
    assert all(abs(i)-1 in ids for c in rows for i in c)
    simple,visible,fixed,expand=reduce_formula(rows,{i+1 for i in ids},w)
    signs={i:expand[i+1] for i in ids if i+1 in expand}
    on={i for i in ids if i+1 in fixed}
    offset=0;cost=Counter();cutoff=6
    long=[]
    simple=set(simple)
    for co,b in linear(signs,on,eqs):
        if not co:
            if b:return 0
        elif len(co)<=cutoff:
            w.charge("eqs",len(co)*(1<<len(co)))
            for bits in product((0,1),repeat=len(co)):
                if sum(x*y for x,y in zip(co.values(),bits))!=b:
                    simple.add(frozenset(-i if x else i for i,x in zip(co,bits)))
        else:long.append((co,b))
    seq=elimination_order(simple,visible,expand,w,8)
    recipe=Recipe(w)
    root=Histograms(seq,recipe,w).compile(seq,simple,visible,cost,offset)
    return tally(recipe,root,long,w).get(0,0)

def trial(args,r,c):
    w=Budget()
    out=dict(key=r["key"],price=r["price"],n=r["n"],work=w,tests=[])
    def check(rows,aux=(),charges=()):
        if len(out['tests'])>=100:raise OverflowError("tests")
        work=Budget()
        total=count(r,rows,work,aux,charges)
        out['tests'].append((total,dict(work)))
        return total
    try:
        assert check([])==c['joint']
        if r['price']=='sign':
            aux,gates,eq=fee(r)
            out.update(aux=aux,gates=gates,eq=eq)
            assert check(gates,aux,[eq])==r['n']
        else:
            extra=clauses(args,r,w)
            out.update(extra=extra)
            assert check(extra)==r['n']
            selected=extra.copy()
            for row in extra:
                candidate=[x for x in selected if x!=row]
                n=check(candidate)
                assert n>=r['n']
                if n==r['n']:selected=candidate
            out.update(selected=selected)
        out['verified']=True
    except OverflowError as e:out['unknown']=str(e)
    print(json.dumps(out,sort_keys=True))

if __name__=='__main__':
    rows=read('transfer806/panel.log')
    controls=read('induced808/run.log')
    for key,args in cases():
        for c in controls:
            if c['key']==json.loads(json.dumps(key)) and c['joint']!=c['n']:
                r=next(t for t in rows if (t['key'],t['price'])==(c['key'],c['price']))
                gc.collect()
                trial(args,r,c)

