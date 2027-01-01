from adaptive519 import *
import json
def generate():
    w,u=Work(),Work()
    data=domain(w)
    pi,rows=setup519(*data)
    pairs,s,v,rep,cubes=data
    out=[]
    for m in models(pairs,s,v,w):
        t=m.table
        for d,C in groups(t,m,pi,cubes,w).items():
            f,F=costs(m,d,rows[t.n],C,u)
            if len(F)==1:continue
            active=[i for i,b in enumerate(f.cols) if not i or any(q[i]!=F[0][i] for q in F)]
            out.append([t.n,d,C,[f.cols[i] for i in active],[[q[i]-F[0][i] for i in active] for q in F]])
    assert len(out)==11
    print(json.dumps([rep,out,w,u],sort_keys=True))
if __name__=='__main__':generate()
