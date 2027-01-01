from moment import *
from functools import lru_cache
n,nodes,row,a,ws,groups,linear=json.loads((base/'simul92/pred.json').read_bytes())
d=Manager(n)
d.node=nodes
g,r,_=inputs(base/'moment88','021')
H=sum(1<<i for i,v in enumerate(a) if v==1)
full=(1<<n)-1
w=Counter()
def mask(x,root,free=0,mandatory=False):
    w['queries']+=1
    if w['queries']>5000:raise OverflowError
    seen={root}
    q=[root]
    out=0
    while q:
        u=q.pop()
        w['edges']+=len(g[u])
        if w['edges']>15000000:raise OverflowError
        out|=r[u][1]
        for v,t in g[u]:
            if v not in seen and (not t or (not mandatory if free>>(abs(t)-1)&1 else bool(x>>(abs(t)-1)&1)==(t>0))):
                seen.add(v)
                q.append(v)
    return out
def path(x,v):
    fixed=0
    while v>1:
        w['bdd']+=1
        if w['bdd']>100000:raise OverflowError
        i,l,h=nodes[v]
        fixed|=1<<(i-1)
        v=h if x>>(i-1)&1 else l
    return fixed
def candidate(i,e,x):
    fixed=0
    for bit in bits(e):
        fixed|=path(x,row[i][str(bit)])
    return x|(full&~fixed)
if __name__=='__main__':
    hist=Counter()
    wit={}
    for i,e,x,*_ in ws:
        for j,y in enumerate([x,candidate(i,e,x)]):
            A=d.value(y,a)
            B=mask(y,i)
            assert B&~A==e
            k=j,e.bit_count(),(H&~B).bit_count(),(A&~B).bit_count()
            hist[k]+=1
            wit[k]=[r[i][0],i,y,A,B]
    print(hist)
    for k in sorted(hist,key=lambda x:x[3]-x[1])[:8]:
        z,i,y,A,B=wit[k]
        print(z,i,k,'free',[v.bit_length() for v in bits(A&~B)][:16])
    print(w)
    Path(sys.argv[1],'witness.json').write_text(json.dumps(list(wit.values())))
