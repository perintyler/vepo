from unit342 import *
def closure342(n,U,rows,L,w):
    possible=set(U)
    while possible:
        start=seeds(n,possible);mask=sum(1<<v for v in possible)
        for u in U-possible:start[-(2*n+u)]=mask
        d,bad=propagate(rows,start,w)
        P={v for v in possible if not bad>>v&1 and files([u for u in possible if not d[-(2*n+u)]>>v&1],L)>=9}
        print("remain",len(P),files(P,L),w,flush=True)
        if P==possible:return P
        possible=P
    return set()
if __name__=='__main__':
    V,C,L,U,hints=evidence()
    w=Work()
    n,rows=problem(V,C,U,hints,w)
    print(sorted(closure342(n,U,rows,L,w)))
