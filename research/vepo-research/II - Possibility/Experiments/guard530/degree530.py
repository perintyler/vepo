from guard530 import *

def order(V,R,w):
    G=graph(V,R)
    A={i:sum(1<<j for j in S) for i,S in G.items()}
    width=0
    for _ in V:
        w.charge('order',len(A))
        i=min(A,key=lambda j:(A[j].bit_count(),j))
        N=A.pop(i)
        width=max(width,N.bit_count())
        q=N
        while q:
            b=q&-q;q-=b
            j=b.bit_length()-1
            A[j]=(A[j]^(1<<i))|(N^b)
            w.charge('fill',1)
    return width
def check(f,O,C,static):
    V,F,roots,occ,arcs=data()
    _,H,_,A,M=encode(V,F,roots,occ,arcs,static)
    for x in [False,True]:
        visited=set(roots)
        while True:
            nxt=visited|{q for q,a in arcs.items() if any(p in visited and (not g or (g>0)==x) for p,g in a)}
            if nxt==visited:break
            visited=nxt
        Y={i:x and (static or any(p in visited for p in paths)) for i,paths in occ.items()}
        # Determine remaining output gates by unit propagation
        only=[r for r in C if all(abs(i) in O for i in r)]
        while O-Y.keys():
            k=len(Y)
            for r in only:
                S=[t for t in r if abs(t) not in Y]
                if len(S)==1 and not any(Y.get(abs(t))==(t>0) for t in r):
                    Y[abs(S[0])]=S[0]>0
            assert len(Y)>k
        X=f.fill(Y)
        assert X is not None and all(any(X[abs(i)]==(i>0) for i in r) for r in C)
        print('witness',x,sum(Y.values()),sum(X.get(M.get(i,i),False) for i in V))

def main():
    for static in [True,False]:
        O,C=inputs(static)
        w=Work()
        f=project(O,C,w)
        print('stats',static,probe(O,C),len(O),len(f.gates),len(f.rules),max(map(len,f.rules)))
        print('degree_width',order(O|set(f.gates),f.rules,w),dict(w))
        check(f,O,C,static)
if __name__=='__main__':main()
