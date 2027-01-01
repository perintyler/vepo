from opt632 import *
from flip632 import flip
def necessary(data):
    left,right,key,W,o,x,y,prog,diag=data
    M=peel(diag,union(o),False)
    L=links(diag,M,Work())
    return strict(*data,L,Work())
def combine():
    P=defaultdict(set)
    for prep in [findings,flip]:
        data=prep()
        L=necessary(data)
        for i,terms in L.items():P[i].update(terms)
    U=union(P)
    for i in P:P[i]={t for t in P[i] if not t&~U}
    w=Work()
    answer=solve(P,w)
    print("combined",len(P),sum(map(len,P.values())),[min(j for j,t in data[2].items() if t==b) for b in bits(answer)],dict(w))
if __name__=="__main__":combine()
