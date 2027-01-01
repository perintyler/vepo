from once248 import *
def cyclic(L,R,A,w):
    H=envelope(L,R,A,w)
    pair=defaultdict(set)
    for comp in scc(H):
        if len(comp)<2:continue
        M=set(comp)
        for v in comp:
            i,a,b=v
            for z in H[v]:
                if z in M:pair[i,z[0]].add((a,z[2]))
    return pair
def inputs252():
    S,B,L,R=json.loads((Path(__file__).parent/'instance.json').read_text())
    S,L,R=map(tuple,(S,L,R))
    _,A=make([list(range(12))]*len(S),B)
    return S,A,L,R
if __name__=='__main__':
    S,A,g,X,B,w=real(sys.argv[1:])
    L,R=sorted(partition(S,A,w),key=lambda Q:not inside(X[0],Q))
    print(json.dumps([S,B,L,R]))
    pairs=cyclic(L,R,A,w)
    for i,j in sorted(pairs):
        print(i,j,len(pairs[i,j]),L[i].bit_count(),R[j].bit_count(),len(pairs[i,j])==L[i].bit_count()*R[j].bit_count())
    print(w)
