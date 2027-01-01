from lower382 import *
import json
def probe(L,R,U,G,C,rep,w):
    with Solver()as s:
        s.add(encode(set(L),R,L,U,3))
        for t in sorted({frozenset(t&U)for t in G}|packs(U,L),key=sorted):
            if len(t)>1:s.add('\n'.join(hybrid(R,t,U,w)))
        for iteration in range(50):
            status=s.check()
            print('probe',len(U),status,s.used,flush=True)
            if status!='sat':break
            X,Y=s.values(L,U);D=X^Y
            assert valid(X,R)and valid(Y,R)and files(D,L)>2 and D<=U
            A,B=[{i for i in rep if rep[i]in S}for S in (X,Y)]
            assert valid(A,C)and valid(B,C)
            print('proposal',sorted(D))
            if len(D)>16:break
            active=[c for c in C if (A^B)&set(map(abs,c))]
            t=sum(map(len,active))
            for m in range(1,2**len(D)-1):
                T={i for j,i in enumerate(sorted(D))if m>>j&1}
                w.charge('exhaust',t)
                if valid(A^{i for i in A^B if rep[i]in T},active):
                    print('cut',sorted(T))
                    s.add('\n'.join(hybrid(R,T,U,w)))
                    break
            else:
                print('lock',json.dumps([sorted(D),*[hex(sum(1<<i for i in S))for S in (A,B)]]),flush=True)
                yield frozenset(D)
                s.add('(assert '+either(f'(not d{i})'for i in sorted(D))+')')
def run():
    V,C,rep,R,L=data()
    w=Work();U,H=sweep(L,R,w)
    B=[]
    for A,G in inspect(L,R,U,H,w):B.extend(probe(L,R,A,G,C,rep,w))
    print('basis',list(map(sorted,minimal(B))),w)
if __name__=='__main__':run()
