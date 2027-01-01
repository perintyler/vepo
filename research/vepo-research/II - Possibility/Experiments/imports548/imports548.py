from helper548 import *
from all547 import instance,solve,rules,simplify_units,min_fill,compile_index
from attachment_check import modules

def expand(buf):
    raw=re.fullmatch(rb'(?:pub(?:\([^)]*\))?\s+)?use\s+(.+);',buf,re.S)
    if not raw:raise ValueError
    toks=re.findall(rb'(?:r#)?[a-zA-Z_]\w*|::|[{},]|\S',raw[1])
    toks=[s.decode('ascii') for s in reversed(toks)]
    def take():
        if not toks:raise ValueError
        return toks.pop()
    def eat(t):
        if toks and toks[-1]==t:
            take()
            return True
        return False
    def ident():
        t=take()
        if not re.fullmatch(r'(?:r#)?[a-zA-Z_]\w*',t,re.ASCII):raise ValueError
        return t.removeprefix('r#')
    def walk(prefix):
        while not eat('{'):
            t=ident()
            if eat('::'):
                prefix=prefix+(t,)
                continue
            if eat('as'):ident()
            yield prefix if t=='self' and prefix else prefix+(t,)
            return
        while not eat('}'):
            yield from walk(prefix)
            if not eat(','):
                if not eat('}'):raise ValueError
                break
    out=list(walk(()))
    if toks:raise ValueError
    return out

def endpoint(path,here,files):
    t,*tail=path
    if t=='crate':key=here[:1]
    elif t=='self':key=here
    elif t=='super':
        key=here[:-1]
        while tail and tail[0]=='super':
            key=key[:-1];tail.pop(0)
    elif t.startswith('vepo_'):key=(t,)
    else:return None
    if not key or not tail:return None
    p=files.get(key+tuple(tail[:-1]))
    if p:return p,tail[-1]

def derive(a,F,inventory,files,w):
    inverse={v:k for k,v in files.items()}
    streams=dict(zip(a.atlas.paths,a.atlas.streams))
    providers=defaultdict(set)
    requests=set()
    reach={}
    for (p,t,r,g,b,v),(names,uses) in zip(F,inventory,strict=True):
        h=streams[p][t][0]
        assert reach.setdefault(p,r)==r
        for ns,name,k,lo,hi in names:providers[p,name].add((h,g))
        for buf in uses:
            w['use']+=1
            try:paths=expand(buf)
            except ValueError:
                w['skipped']+=1
                continue
            for path in paths:
                w['leaves']+=1
                target=endpoint(path,inverse[p],files)
                if target:
                    requests.add((p,t,h,r,g,*target))
    out=set()
    proof=[]
    for p,t,h,r,g,q,name in sorted(requests):
        heads=providers[q,name]
        if any(sign*h>=0 and not any(sign*d>=0 for d,i in heads) for sign in (-1,1)):
            w['no_support']+=1
            continue
        w['supported']+=1
        rows=[]
        for choices in [{reach[q]},{i for d,i in heads}]:
            row=({-g,-r}|choices)-{-TRUE}
            if TRUE in row or any(-z in row for z in row):continue
            assert row
            rows.append(tuple(sorted(row)))
        out.update(rows)
        proof.append((p,t,q,name,rows))
    return sorted(out),proof

def count(M,C,w):
    z=simplify_units(C,w)
    if z is None:return 0
    pins,R=z
    free=set(M)-set(map(abs,pins))
    graph={i:set() for i in free}
    for c in R:
        S=set(map(abs,c))
        for i in S:graph[i].update(S-{i})
    o,_=min_fill(graph,w)
    I=compile_index(free,R,o,w)
    return I[0]

def main():
    a,F,C,T,W,base=instance()
    image,x,I,fixed,lost=solve(a,C,T,W)
    old,new=map(read_snapshot,REFS)
    files=modules(old)|modules(new)
    names=[c for c,r in rules()]
    streams=dict(zip(a.atlas.paths,a.atlas.streams))
    w=Work()
    inventory=read_inventory([streams[p][t][1] for p,t,*_ in F],w)
    R,proof=derive(a,F,inventory,files,w)
    print('guards',len(R),sum(c in C for c in R),dict(w))
    for tag,state in [('old',observe(a.atlas.paths,old,w)),('new',observe(a.atlas.paths,new,w)),('winner',image)]:
        actual=read_inventory(list(state.values()),w)
        U=Counter((p,b) for p,(n,uses) in zip(state,actual) for b in uses)
        V=Counter()
        for (p,t,r,g,b,v),(_,uses) in zip(F,inventory):
            if p not in state:continue
            h=streams[p][t][0]
            if h and (x[abs(g)]!=(g>0) if tag=='winner' else (h>0)!=(tag=='new')):continue
            V.update((p,u) for u in uses)
        print(tag,sum(U.values()),sum((U-V).values()),sum((V-U).values()))
        assert U==V
    wins=[c for i,t in enumerate(T) if i not in lost for c in t]
    misses=[(p,t,q,name,c,all(abs(j) in fixed for j in c)) for p,t,q,name,rows in proof for c in rows if not satisfies(c,x)]
    print('miss',len(misses),sum(z[-1] for z in misses))
    for row in misses[:10]:print('example',row)
    print('survive',count(x,C+wins+R,w),count(x,C+wins+R+names,w),dict(w))
    print('json',json.dumps([R,proof]))
if __name__=='__main__':main()
