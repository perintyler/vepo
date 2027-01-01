from mass320 import *
from source_ordinal import quotient
def data():
    X,D=inputs()
    labels=json.loads((Path(__file__).parent.parent/'certificate317'/'data.json').read_bytes())['p']
    rep,C=quotient(X,D,Work())
    L=defaultdict(set)
    for i,v in rep.items():L[v].add(labels[i-1])
    return X,D,{i:{labels[i-1]}for i in X},set(rep.values()),C,dict(L)
def arcs(V,C,w,mode=0):
    G={i:set()for i in V}
    for c in C:
        A=[-x for x in c if x<0];B=[x for x in c if x>0]
        if mode<0 and len(c)>2:continue
        if mode==1:A=A[:1]
        if mode==2:B=B[:1]
        w.charge("arcs",len(A)*len(B),1000000)
        for v in A:G[v].update(B)
    return G
def files(row,L):return len(set().union(*(L[v]for v in row)))
def sizes(G,L,w):
    return sorted([(files(row,L),len(row))for row in components(G,w)],reverse=True)
def main():
    X,D,P,V,C,L=data()
    for t,(U,R,K)in enumerate([(X,D,P),(V,C,L)]):
        for m in [-1,0,1,2]:
            w=Work();G=arcs(U,R,w,m)
            rows=sizes(G,K,w)
            print("width",t,m,len(rows),rows[:6],w)
    print("closure",sizes(implications(X,D,Work()),P,Work())[:6])
if __name__=='__main__':main()
