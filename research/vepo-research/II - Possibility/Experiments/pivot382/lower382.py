from packs382 import *
from isolate339 import Solver,encode,either
from hybrid341 import hybrid
def find(L,R,U,C,rep,w,bit):
    with Solver()as s:
        s.add(encode(set(L),R,L,U,3))
        s.add(f'(assert d{bit})')
        for t in sorted(packs(U,L),key=sorted):
            if len(t)>1:s.add('\n'.join(hybrid(R,t,U,w)))
        for iteration in range(4):
            status=s.check()
            print('probe',bit,status,s.used,flush=True)
            if status!='sat':break
            X,Y=s.values(L,U);D=X^Y
            assert valid(X,R)and valid(Y,R)and files(D,L)>2 and bit in D
            assert D<=U
            print('proposal',sorted(D))
            if len(D)>16:break
            active=[c for c in R if D&set(map(abs,c))]
            for m in range(1,2**len(D)-1):
                T={i for j,i in enumerate(sorted(D))if m>>j&1}
                w.charge('exhaust',sum(map(len,active)))
                if valid(X^T,active):
                    s.add('\n'.join(hybrid(R,T,U,w)))
                    break
            else:
                A,B=[{i for i in rep if rep[i]in S}for S in (X,Y)]
                assert valid(A,C)and valid(B,C)
                print('lock',bit,files(D,L),*(hex(sum(1<<i for i in S))for S in (A,B)))
                return D
    return set()
def run():
    V,C,rep,R,L=data()
    w=Work();U,H=sweep(L,R,w)
    drop={952,1616,1787,1649}
    left=list(extend(L,R,U-drop,H,w))
    print("upper",len(left),[sorted(s)for s,g in left],w)
    W=Work();used=set();k=0
    for bit in [1649,1616,952,1787]:
        A=U-((drop-{bit})|used)
        D=find(L,R,A,C,rep,W,bit)
        assert D<=A
        used.update(D)
        k+=bool(D)
    print("packing",k,W)
if __name__=='__main__':run()
