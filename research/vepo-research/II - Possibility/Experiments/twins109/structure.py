from signatures import *

tags=['402','513','604','615']
def analyze(t):
    C=union(t.d.supports[v] for v in t.primary_reads)
    D=reduce(and_,(p[2] for p in t.ob.values()))
    vertices=union(union(p.keys()) for p in t.exceptions)
    edges={(i,j) for p in t.exceptions for i in p for j in p if i<j}
    pairs={(i,j) for p in t.exceptions for i in p for j in p if i<j and t.d.apply(p[i],p[j])}
    return C,D,vertices,edges,pairs

if __name__=='__main__':
    for tag in tags:
        t=Groups(tag)
        C,D,P,edges,pairs=analyze(t)
        print(tag,labels(C),labels(D),labels(D&~C),labels(P))
        for f in [edges,pairs]:
            print('edges',labels(union(i|j for i,j in f)),sorted(labels(i|j) for i,j in f))
        print('visits',t.d.visits)
