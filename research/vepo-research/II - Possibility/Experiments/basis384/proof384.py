from basis384 import *
from pathlib import Path
def targets():
    return minimal([frozenset(json.loads(s[5:])[0])for s in (Path(__file__).parent/'main.log').read_text().splitlines()if s.startswith("lock ")])
def certify(L,R,U,G,B,w):
    n=max(L)
    while files(U,L)>2:
        w.charge("proof",1,60)
        P={frozenset(t&U)for t in G}|packs(U,L)
        rows=obstruction(n,R,U,sorted([t for t in P if len(t)>1],key=sorted),w)
        rows.extend([-(i+2*n)for i in sorted(b)]for b in B if b<=U)
        facts,bad=propagate(n,rows,U,w)
        A=set(); H=set()
        for v in U:
            if bad>>v&1:continue
            possible={i for i in U if not facts[-(2*n+i)]>>v&1}
            if files(possible,L)<=2:continue
            A.add(v)
            tied=frozenset(i for i in U if facts[2*n+i]>>v&1)
            if files(tied,L)<=2 and len(tied)>1:H.add(tied)
        print("left",sorted(A),len(H-P))
        if A==U and not H-P:return A
        U=A;G=H|P
    return set()
def run():
    V,C,rep,R,L=data()
    B=targets()
    w=Work();U,H=sweep(L,R,w)
    for A,G in inspect(L,R,U,H,w):
        print("region",len(A),flush=True)
        print("unknown",sorted(certify(L,R,A,G,B,w)))
    print(w)
if __name__=='__main__':run()
