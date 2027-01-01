from upper369 import *
from gate364 import units
from itertools import combinations
from collections import Counter
def contexts(H,R,w):
    keep=exclude(R,H,w)
    high={a&b for a in keep for b in keep if (a&b).bit_count()>7}
    return [tuple(x for j,x in enumerate(H)if m>>j&1)for m in sorted(high,key=lambda i:(-i.bit_count(),i))]
def simplify(L,R,P,facts,w):
    touched={abs(x)for r in P for x in r}
    fixed={i for i in facts if abs(i)not in touched}
    B={v:L[v]for v in L if v not in fixed and -v not in fixed}
    Q=[]
    for c in R:
        w.charge("restrict",len(c))
        if not fixed.intersection(c):
            row=tuple(x for x in c if -x not in fixed)
            assert row
            Q.append(row)
    return reduce_plan(B,Q,P)
def main():
    V,C,rep,R,L=data()
    P=plan(1534);H=[x for row in P for x in row]
    w=Work();cases=contexts(H,R,w)
    print(len(cases),Counter(map(len,cases)))
    U,F=refine(L,R,Work(),2,set(L),set())
    print("uncertain",len(U),len(F))
    for M in cases:
        facts=units(R,{-x for x in M},w)
        assert facts
        partial={};done=False
        for size in range(len(M)-7,0,-1):
            for omit in combinations(map(abs,M),size):
                w.charge('cases',1,2000)
                QP=remove(P,set(omit))
                try:B,Q=simplify(L,R,QP,facts,w)
                except ValueError:continue
                parts=[p for p in regions(U&set(B),Q,w)if breadth(p,L)>2]
                if not parts:
                    print('structural',M,omit,len(M)-size);done=True;break
                partial[omit]=[(len(p),breadth(p,L))for p in parts]
            if done:break
        if not done:print('open',M,len(partial),sorted(partial.items(),key=lambda p:sum(n for n,b in p[1]))[:4])
    print(w)
if __name__=='__main__':main()
