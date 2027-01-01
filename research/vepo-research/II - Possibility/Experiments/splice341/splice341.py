from hybrid341 import *
def cuts(X,Y,C,w):
    D,R=project(X,Y,C,w)
    result=set()
    for j in (0,1,2):
        H={i:set()for i in D}
        for A,B in R:
            if j==0:
                for a in A:H[a].update(B)
            else:H[A[1-j]].add(B[1-j])
        cc=components(H,w)
        if len(cc)==1:continue
        for r in cc:
            T=frozenset(r)
            if all(H[i]<=T for i in T)or all(not H[i]&T for i in D-T):
                assert rejected(X,Y,C,T)
                result.add(T)
    return sorted(result,key=lambda r:(len(r),sorted(r)))
def solve(V,C,L,U,lazy,w):
    seen=set()
    with Solver()as s:
        s.add(encode(V,C,L,U,9))
        for j in range(80 if lazy else 1):
            status=s.check()
            print("test",lazy,j,status,s.used,s.size,len(seen),flush=True)
            if status!='sat':break
            X,Y=s.values(V,U)
            assert files(X^Y,L)>=9 and isolated(X,Y,C)
            A,B=graphs(X,Y,C,w)
            batch=cuts(X,Y,C,w)
            print('candidate',len(A),files(A,L),sizes(A,L,w)[0],sizes(B,L,w)[0],len(batch),flush=True)
            if not batch:
                print('survivor',hex(sum(1<<v for v in X)),hex(sum(1<<v for v in Y)))
                return
            if not lazy:break
            for T in batch:
                assert T not in seen
                seen.add(T)
                s.add('\n'.join(hybrid(C,T,U,w)))
if __name__=='__main__':
    _,_,_,V,C,L=data()
    U=max(regions(V,C,Work()),key=len)
    for lazy in (False,True):
        w=Work()
        solve(V,C,L,U,lazy,w)
        print(w)
