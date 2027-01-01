from twice291 import *
from order295 import audit,test,options,src,parse,states
from pack292 import recipe,project292,pack
def mods(b):
    return [n.decode()for n in re.findall(rb'(?m)^(?:pub(?:\([^)\n]+\))?[ \t]+)?mod[ \t]+([a-zA-Z_]\w*)[ \t]*;',b)]
def require(g,R):
    if 0 in R:return None
    row=set(R)
    if g:row.add(-g)
    if any(-i in row for i in row):return None
    assert row and min(row)<0<max(row)
    return tuple(sorted(row))
def build(folder,w):
    D=read(folder)
    audit(D,{})
    cuts,failed=bounds(D)
    path,B,L=compile_model(D,cuts,set(),True,w)
    P=sorted(set().union(*D))
    T=parse(D,{})
    mismatch=[(i,mods(d[p]),T[d[p]])for d in D for i,p in enumerate(P)if src(p)and d.get(p)and mods(d[p])!=T[d[p]]]
    print("mismatch",mismatch[:3])
    assert not mismatch
    C=set()
    for i,p in enumerate(P):
        if not src(p):continue
        for g,b in B[i]:
            for n in mods(b):
                q,=[q for q in options(p,n,b)if q in P]
                r=P.index(q)
                c=require(g,[h for h,v in B[r]if v])
                if c:C.add(c)
    print("extra",Counter(map(len,C)),len(C-set(L)))
    return D,path,B,L,sorted(set(L)|C)
def bound(path,C,w):
    lo=propagate(path,C,w)
    w.charge('stored',sum(map(len,lo.values())),200000)
    f=Tie(path,lo,w)
    print("width",f.base,flush=True)
    if f.base>8:return
    x,cores=master(f,8,w)
    assert all(full(path,lo,c)[0]>8 for c in cores)
    assert full(path,lo,f.V^x)[0]<=8
    print("bound",x.bit_count(),list(labels(x)),len(cores),w,flush=True)
    return x
if __name__=='__main__':
    w=Work()
    D,path,B,L,C=build(sys.argv[1],w)
    print("compile",w)
    assert bound(path,L,Work()).bit_count()==12
    omit=bound(path,C,Work())
    if omit:
        for h in (37,28):
            flag,Q=attempt(path,C,omit,h,8,Path(sys.argv[2])/str(h))
            if Q:
                print("steps",len(list(filter(bool,Q))))
                if omit.bit_count()==12:
                    R=recipe(D,B,path,list(filter(bool,Q)))
                    A={p:b''.join(D[t][p][a:b]for t,a,b in spans)for p,spans in R['partial'].items()}
                    T=parse(D,A)
                    print("violations",[test(X,T)for X in states(R,D,A)])
                break
