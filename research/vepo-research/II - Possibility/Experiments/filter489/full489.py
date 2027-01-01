from pack483 import *
from verify489 import replay
from fixed489 import compile_file
from hashlib import sha256
def plans(cache,L,W,A):
    names,data0,fixed,C,ts=lazydata(cache,L)
    models={n:make(t,C,W) for n,t in ts.items()}
    base={n:sum(1<<i for i in select(M,L)) for n,M in models.items()}
    curves={n:local(M,A,2) for n,M in models.items()}
    F={n:(models[n].prices,*events(models[n],2,saved[n],A)) for n,r in curves.items() if r[0][0]>r[2][0]}
    assert all(cost(models[n].prices,v)==curves[n][0][0] for n,v in base.items())
    dp=combine(curves,2,A)
    root=Path(__file__).parent.parent
    one=ast.literal_eval([s.split(" ",2)[2].rsplit(" ",1)[0] for s in (root/'price479'/'checked.log').read_text().splitlines() if s.startswith("winner ")][-1])
    two=ast.literal_eval([s.split(" ",2)[2] for s in (root/'pivot485'/'react.log').read_text().splitlines() if s.startswith("plan ")][-1])
    out=[("exact",0,{},12956)]
    for b,sel,total in [(1,one,12347),(2,two,12009)]:
        value,count,allocation=dp[b]
        sep={n:curves[n][j][2] for n,j in zip(curves,allocation,strict=True) if j}
        out.extend([("separate",b,sep,value),("coupled",b,sel,total)])
    for key,b,sel,total in out:
        assert check(F,sel,A)==b
        assert sum(cost(models[n].prices,v) for n,v in (base|sel).items())==total
    return names,data0,fixed,ts,models,base,out
def splits(arrays):
    return {k:((len(v) or 1),next(w for w in [1,2,4] if max(v,default=0)<1<<(8*w))) for k,v in sorted(arrays.items())}
def main():
    L,W,A=Work(),Work(),Work()
    names,data0,fixed,ts,M,base,out=plans(sys.argv[1],L,W,A)
    print(dict(L),dict(W),dict(A),flush=True)
    for key,b,sel,total in out:
        if b:continue
        for post in [True,False]:
            U,V=Work(),Work()
            menus={n:[i for i in range(n) if mask>>i&1] for n,mask in (base|sel).items()}
            src,size,a=compile_file(ts,M,menus,len(names),U,post)
            assert len(a['program'])==total and size==sum(k*w for k,w in splits(a).values())
            degree=[j-i for i,j in zip(a['updates'],a['updates'][1:])]
            print("program",post,key,b,total,size,len(a['rootpos']),len(a['dest']),max(degree),sha256(src.encode()).hexdigest(),dict(U),flush=True)
            print('arrays',splits(a))
            target=0
            if b:
                def witness():
                    for n,z in sel.items():
                        for x in subsets(M[n].optional):
                            scores=[sum(v[x&m] for m,v in row) for row in M[n].roots]
                            V.charge("target",sum(map(len,M[n].roots)))
                            if min(scores[j] for j in menus[n])-min(scores)==b:return x
                target=witness()
                assert target is not None
            print('target',target)
            state=replay(target,b,src,ts,names,data0,fixed,menus,V)
            print('state',key,b,state,dict(V),flush=True)
if __name__=='__main__':main()
