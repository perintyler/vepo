from fast651 import *
from data647 import data
from proof636 import model
from hashlib import sha256

def mate(F,i,w):
    U=unit(F,{i},w)
    W=unit(F,{-i},w)
    if U is None or W is None:return set()
    return {abs(t) for t in U if -t in W}

def tryone(parts,idx,V,F,G,D,K,i,S,w):
    if not S:return
    rows=F+[toggled(r,S) for r in F if not S.isdisjoint(scope(r))]
    for gs,tab,P,_ in idx:
        for bad,entries in tab.items():
            for M,forbid,items in entries:
                if not (any(i in scope(g) for g in bad) or any(i in scope(e) for e in forbid) or any(i in scope(r) for p,r,n in items)):continue
                C=rows+[g for g in gs if g not in bad]+[(-t,) for g in bad for t in g]
                C+=[tuple(-v for v in r) for r in forbid]
                w.charge('models',1,2000)
                u=Work()
                x=model(V,C,(),[],u)
                if x is None:continue
                y=toggle(x,S)
                assert valid(x,F) and valid(y,F)
                out=[]
                for z in (x,y):
                    a=read(idx,z,w)
                    b=solve(parts,z,w)
                    masks=lambda res:{k:{select(v,j) for j in range(v.ways)} for k,v in res.items()}
                    assert masks(a)==masks(b)
                    for k,edits in masks(a).items():
                        for L in edits:
                            r=toggle(z,L)
                            assert valid(r,F+G) and labels(z,D)==labels(r,D) and price(z,r,L,K)==k
                    out.append(masks(a))
                if out[0]!=out[1]:return x
if __name__=='__main__':
    for p,V,F,G,D,chunks in data():
        K=[(path,(r,g),b) for path,j,r,g,b,_ in chunks]
        w=Work()
        parts=pieces(F,G,D,K,Work())
        idx,H,N=index(parts,Work())
        covered=set()
        blocks=[]
        missing=[]
        for i in sorted(N):
            S=mate(F,i,w)
            x=tryone(parts,idx,V,F,G,D,K,i,S,w)
            if x is None:
                for gs,tab,P,_ in idx:
                    for bad,entries in tab.items():
                        for M,L,B in entries:
                            if i in M and M&N=={i}:
                                S=M
                            elif (i,) in L:
                                A={-t for g in bad for t in g}
                                left=unit(F,A|{-i},w)
                                right=unit(F,A|{i},w)
                                S={abs(t) for t in left if -t in right}
                            else:continue
                            if S&N!={i} or S&covered:continue
                            x=tryone(parts,idx,V,F,G,D,K,i,S,w)
                            if x is not None:break
                        if x is not None:break
                    if x is not None:break
            if x is None or covered&S:
                missing.append((i,sorted(S)))
                continue
            blocks.append(sorted(S))
            covered.update(S)
            print("pair",p,i,sorted(S),hex(sum(1<<j for j in V if x[j])))
        print("bound",p,len(V),len(N),len(blocks),missing,dict(w))
