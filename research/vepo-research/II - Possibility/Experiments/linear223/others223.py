from linear223 import *
for (t,n,g,R,C),(tag,(J,cert))in zip(fixtures(),saved(),strict=True):
    assert t==tag
    if t!='604':continue
    A=Model(n,g,R,Work())
    diff,=[d for d,z in cert if d.bit_count()==2]
    assert len(cert)==31 and all(not a&b for (a,_),(b,_) in combinations(cert,2))
    p,L=project(A,J)
    for S in (J^diff,J|diff):
        w=Work()
        if bad(A,S):
            print("support failure",S,bad(A,S));continue
        print("other",S,S.bit_count())
        p,L=project(A,S)
        seed=[(s,x&S)for _,Z in cert for s,x in zip((1,-1),Z)]
        status,data=solve(p,L,S,seed,w)
        print(S,status,json.dumps(data,separators=(',',':')),w,flush=True)
