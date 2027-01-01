from proj542 import *

cores=[(467,474,1197),(586,593,604),(1506,1507),(566,567,571,572,573),(656,1162,1500,1501,1502,1503),(47,49,54,55),(1162,1500,1501,1502,1503,1504)]

def requirements(r,g,take):
    return [(r,),(g,)] if take else [(-r,-g)]

def simplify_units(rows,w):
    fixed={TRUE}
    while True:
        out=[]
        units=set()
        for c in rows:
            w.charge('scan',len(c))
            if fixed.intersection(c):continue
            r=tuple(i for i in c if -i not in fixed)
            if not r:return None
            if len(r)==1:
                if -r[0] in units:return None
                units.add(r[0])
            else:out.append(r)
        if not units:return fixed-{TRUE},out
        fixed.update(units)
        rows=out

def cover(cs,W,w):
    hits=Counter()
    for j,c in enumerate(cs):
        for i in c:hits[i]|=1<<j
    table={0:(0,1,())}
    for i,m in sorted(hits.items()):
        assert W[i]>0
        nxt=table.copy()
        w.charge('labels',len(table))
        for k,(v,n,y) in table.items():
            z=k|m
            d=v+W[i]
            if z not in nxt or nxt[z][0]>d:
                assert len(nxt)<400000
                nxt[z]=(d,n,y+(i,))
            elif nxt[z][0]==d:
                nxt[z]=(d,n+nxt[z][1],nxt[z][2])
        table=nxt
    return table[(1<<len(cs))-1]

def enforce(S,T):
    return [c for i in S for c in requirements(T[i][2],T[i][3],T[i][-1])]

def main():
    N,M,D,F=frequencies()
    a=Attached(*map(read_snapshot,REFS))
    C=a.clauses+[(-2006,2005)]
    T=[(p,t,r,g,b,v*2>N) for p,t,r,g,b,v in F if 2*v!=N]
    W=[b*abs(N-2*v) for p,t,r,g,b,v in F if 2*v!=N]
    base=sum(b*min(v,N-v) for p,t,r,g,b,v in F)
    w=Work()
    for c in cores:
        print('core',c,simplify_units(C+enforce(c,T),w) is None,min(W[i] for i in c)/N)
    v,n,y=cover(cores,W,w)
    print('bound',(v+base)/N,n,y)
    for i in y:print('lose',i,T[i],W[i]/N)
    for j in range(len(cores)):
        d,_,_=cover(cores[:j]+cores[j+1:],W,w)
        print('remove',j,(v-d)/N)
    pack=max(sum(min(W[i] for i in c) for c in cs) for bits in product([0,1],repeat=len(cores)) for cs in [[c for f,c in zip(bits,cores) if f]] if len(set().union(*cs))==sum(map(len,cs)))
    print('pack',(v-pack)/N)
    fixed,R=simplify_units(C+enforce(set(range(len(T)))-set(y),T),w)
    free=set(M)-set(map(abs,fixed))
    graph={i:set() for i in free}
    for c in R:
        S=set(map(abs,c))
        for i in S:graph[i].update(S-{i})
    order,_=min_fill(graph,w)
    I=compile_index(free,R,order,w)
    print('extensions',len(free),len(R),I[0],dict(w))
    if I[0]:
        x={abs(i):i>0 for i in fixed}|address(I,0,w)
        assert objective(F,N,x)==base+v
        assert all(satisfies(c,x) for c in C)
        y=lift(a.atlas,{i:x[i] for i in a.source},a.archive)
        image=observe(a.atlas.paths,a.atlas.materialize(y),Work())
        print('witness',fingerprint(image))
        run=native()
        print(run('batch',image,True),run('recursive',image))
if __name__=='__main__':main()
