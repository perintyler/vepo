from logic221 import *
from itertools import product
from learn220 import add

def bad(A,J,limit=None):
    d=A.d
    failures=set()
    def rec(row,budget):
        if 0 in row:return
        i=min(d.nodes[t][0]for t in row)
        if i>d.n:return (0,)*len(row)
        key=row,budget
        if key in failures:return
        A.w.charge("visits",1)
        b=1<<(i-1)
        active=[j for j,t in enumerate(row)if d.nodes[t][0]==i]
        # Whenever possible choose the same bit for every lost action.
        # At a skipped level the choice is unconstrained.
        for v in range(2):
            nxt=tuple(d.nodes[t][v+1] if d.nodes[t][0]==i else t for t in row)
            z=rec(nxt,budget)
            if z is not None:return tuple(m|v*b for m in z)
        if budget and not b&J and len(active)>1:
            choices=[[v for v in range(2)if d.nodes[row[j]][v+1]]for j in active]
            for pat in product(*choices):
                if len(set(pat))<2:continue
                A.w.charge("mixed",1)
                nxt=list(row)
                for j,v in zip(active,pat):nxt[j]=d.nodes[row[j]][v+1]
                z=rec(tuple(nxt),None if budget is None else budget-1)
                if z is not None:
                    ans=list(z)
                    for j,v in zip(active,pat):ans[j]|=b*v
                    return tuple(ans)
        if len(failures)>=200000:raise OverflowError("simultaneous")
        failures.add(key)
    # -1 signals unrestricted
    x=rec(tuple(A.loss),-1 if limit is None else limit)
    A.w["peak"]=max(A.w["peak"],len(failures))
    failures.clear()
    return x

def support(A):
    w=A.w
    edges=set()
    cert={}
    limit=1
    for step in range(400):
        J=transversal(edges,w)
        z=bad(A,J,limit)
        if z is None:
            if limit is None:
                print("exact",J.bit_count(),J,len(edges),step,w,flush=True)
                print("graph",json.dumps([J,[(D,cert[D])for D in sorted(edges)]]),flush=True)
                return J
            print("level",limit,J.bit_count(),len(edges),w["visits"],flush=True)
            limit=None if limit==2 else limit+1
            continue
        D=union(z[0]^r for r in z)
        assert D and not D&J and all(not (A.audit(m)>>j&1)for j,m in enumerate(z))
        add(D,edges)
        cert[D]=z
    raise OverflowError('iterations')
if __name__=='__main__':
    for t,n,g,R,c in fixtures():
        w=Work()
        print("case",t,flush=True)
        try:
            A=Model(n,g,R,w)
            support(A)
        except OverflowError as e:print("stop",t,e,w,flush=True)
