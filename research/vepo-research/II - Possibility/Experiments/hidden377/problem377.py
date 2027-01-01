from bridge376 import *
def instance():
    V,C,old,r,l=data()
    rep,R=quotient(set(old),[t for t in C if t!=(-2127,2132)],Work())
    L=defaultdict(set)
    for i,v in rep.items():L[v].add(V[i-1])
    U,Q,T=eliminate(L,R,1,(1,-1),Work())
    assert replay(L,R,1,T,Work())==(U,Q)
    return {v:L[v]for v in U},Q,[X&U for X in oldseeds(C,old,r,l)]
if __name__=='__main__':
    L,Q,P=instance()
    for row in Q:print(row)
