from larger390 import *
def pools(R,h,w):
    start=min(h);arcs=defaultdict(list)
    for c in R:
        w.charge('read',len(c))
        scope=[i for i in c if abs(i)in h]
        if len(scope)!=2:continue
        a,b=scope
        G=frozenset(c)-set(scope)
        arcs[-a].append((b,G));arcs[-b].append((a,G))
    def visit(path,remaining,G):
        for u,D in arcs[path[-1]]:
            w.charge('arcs',1)
            if abs(u)in remaining:yield from visit(path+(u,),remaining-{abs(u)},G|D)
            if u==start and not remaining:yield path,G|D
    return list(visit((start,),h-{start},frozenset()))
def run():
    V,C,rep,R,L=data();B=targets()
    w=Work();uses=Counter()
    for j,h in enumerate(B):
        assert files(h,L)>2
        for path,G in pools(R,h,w):
            print('cycle',j,path,sorted(G))
            X=units(R,{-x for x in path},w)
            Y=units(R,set(path),w)
            if X is None or Y is None:continue
            results=Counter()
            for g in sorted(G):
                key='absent'
                for m in range(1,(1<<len(path))-1):
                    S={x if m>>i&1 else -x for i,x in enumerate(path)}
                    U=units(R,S|{g},w)
                    if U is None:continue
                    extras=U-X-Y-{g}
                    if extras:
                        if key=='absent':key='extra'
                        continue
                    P=attempt(R,X,U,Y,w)
                    if isinstance(P,list):
                        key='ok';break
                    key='clash'
                results[key]+=1
                if j==1:print('guard',g,key)
            print("stats",j,results,flush=True)
    print(w)
if __name__=='__main__':run()
