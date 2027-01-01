from pair368 import *
def cuts(A,B,R,L):
    D=A^B
    edges={v:set()for v in D};causes=defaultdict(list)
    for c in R:
        if any((abs(x)in A)==(x>0)and abs(x)not in D for x in c):continue
        X=[abs(x)for x in c if (abs(x)in A)==(x>0)]
        Y=[abs(x)for x in c if (abs(x)in B)==(x>0)]
        if len(X)==len(Y)==1:
            edges[X[0]].add(Y[0])
            causes[X[0],Y[0]].append(tuple(x for x in c if abs(x)not in D))
    for row in components(edges,Work()):
        if breadth(row,L)<=2:continue
        print('scc',sorted(row),breadth(row,L))
        for a in sorted(row):
            for b in sorted(set(row)&edges[a]):print(a,b,causes[a,b])
def main(L,R,C,rep,omit):
    P=remove(small,omit)
    W,Q=reduce_plan(L,R,P)
    U,F=refine(W,Q,Work(),2,set(W),set(map(frozenset,HINTS)))
    D=max(regions(U,Q,Work()),key=lambda t:breadth(t,W))
    print('pool',sorted(D))
    with Solver()as s:
        s.add(obs(set(W),Q,W,D,3))
        for t in sorted({t&D for t in F if len(t&D)>1},key=sorted):s.add('\n'.join(hybrid(Q,t,D,Work())))
        anchor={x for row in P for x in row if x>0}
        for j in range(24):
            status=s.check()
            print("test",j,status,s.used)
            if status!='sat':break
            A,B=s.values(W,D)
            assert valid(A|anchor,R)and valid(B|anchor,R)
            lift(A|anchor,B|anchor,C,rep)
            cuts(A|anchor,B|anchor,R,L)
            s.add('(assert '+either('d'+str(v)if v not in A^B else '(not d'+str(v)+')'for v in sorted(D))+')')
if __name__=='__main__':
    from collections import defaultdict
    V,C,rep,R,L=data()
    force(L,R,C,rep)
    for omit in [{1426},{1426,1427}]:main(L,R,C,rep,omit)
