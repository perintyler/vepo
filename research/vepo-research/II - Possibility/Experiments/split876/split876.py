from trace873 import *
from route_components import closure
from route_address import pins
from effect_spectrum import formula
from preference_cores import simplify_units
E=Path(__file__).parent

def quotient(A,H,K,w):
    rows,pay,flags=formula(A,pins(A),H,{},K,w)
    rows,V,f,rep=closure(rows,pay|set(flags),w)
    signs={j:rep[i] for i,j in flags.items() if i in rep}
    on={j for i,j in flags.items() if i in f}
    cost=Counter(rep[i] for i in pay if i in rep)
    return V,frozenset(tuple(sorted(c)) for c in rows),set(map(abs,signs.values())),cost,on,signs,len(pay&f)

def structure(V,rows,w):
    if len(V)>8192:raise OverflowError('variables')
    g={i:set() for i in V}
    for c in rows:
        w.charge('primal',len(c)**2,2000000)
        vs=set(map(abs,c))
        for i in vs:g[i].update(vs-{i})
    parts=[]
    rest=set(V)
    w.charge('components',len(rest))
    for v in sorted(V):
        if v not in rest:continue
        stack=[v];rest.remove(v);block={v}
        while stack:
            i=stack.pop()
            for j in g[i]&rest:
                stack.append(j);block.add(j);rest.remove(j)
        parts.append(block)
    return g,sorted(parts,key=lambda b:(-len(b),min(b)))

def cut(V,rows,vis,w):
    g,parts=structure(V,rows,w)
    large=parts[0]
    out=dict(V=len(V),hidden=len(V-vis),parts=sorted(Counter(map(len,parts)).items()),
             max_hidden=max((len(g[i]) for i in large-vis),default=0))
    if not large&vis:return out
    pivot=min(large&vis,key=lambda i:(-len(g[i]),i))
    out.update(pivot=pivot,degree=len(g[pivot]),branches=[])
    sub=[c for c in rows if abs(c[0]) in large]
    for t in [pivot,-pivot]:
        res=simplify_units([(t,),*sub],w)
        if res is None:out['branches'].append(None);continue
        fixed,tail=res
        _,cc=structure(large-set(map(abs,fixed)),tail,w)
        out['branches'].append([len(fixed),len(cc),max(map(len,cc),default=0)])
    return out

if __name__=='__main__':
    for row,route,K,w in panel():
        r=dict(key=row['key'],work=w)
        for name,x in [('a',route.start),('b',route.end)]:
            V,rows,vis,*_=quotient(x,route.rows,K,w)
            r[name]=cut(V,rows,vis,w)
        print(json.dumps(r,sort_keys=True))
