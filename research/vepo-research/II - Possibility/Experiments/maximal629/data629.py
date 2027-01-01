from valid628 import inputs628,merge,project,Work,inputs,offset,TRUE,Counter,defaultdict,Random,prod
from functools import reduce,cache
from operator import or_
def bits(x):
    while x:
        b=x&-x
        yield b
        x-=b
def union(S):return reduce(or_,S,0)
def fold(rows,Y):
    links=defaultdict(set)
    for r in rows:
        for t in r:links[t].add(tuple(v for v in r if v!=t))
    rep={}
    return {i:rep.setdefault(frozenset(links[i]),i) for i in sorted(Y)}
class Data:
    def __init__(self,name):
        V,C,D=inputs628(name) if name!='base' else inputs()[:3]
        w=Work()
        Q,A=project(V,C,D,w,False,100)
        Y={offset+j for j in D}
        M,W,alias=merge(Q,Y)
        H={abs(t) for row in M for t in row if abs(t)<offset}
        L,B=project(H,M,{},w,False,1000000)
        assert not w['left'] and all(t<-offset for row in L for t in row)
        rows=[tuple(sorted(-t for t in row)) for row in L]
        reps=fold(rows,set(W))
        self.nodes={i:1<<k for k,i in enumerate(sorted(set(reps.values())))}
        self.label={i-offset:self.nodes[reps[alias[i]]] for i in sorted(Y)}
        self.F=tuple(sorted({union(self.nodes[reps[t]] for t in row) for row in rows}))
        self.U=union(self.nodes.values())
        self.W=Counter(self.label.values())
        def witness(mask,v):
            X={TRUE:True}
            def value(t):return X[abs(t)]==(t>0)
            def reverse(archive):
                for i,pos in reversed(archive):
                    v.charge('reconstruct',sum(map(len,pos)))
                    assert i not in X
                    X[i]=any(not any(value(t) for t in row if t!=i) for row in pos)
            X.update({i:bool(mask&self.label[i-offset]) for i in Y})
            reverse(B)
            reverse(A)
            assert set(X)==set(V)|Y|{TRUE}
            v.charge("validate",sum(map(len,C))+len(D)*2)
            assert all(any(map(value,row)) for row in C)
            assert all(all(map(value,pair))==X[offset+j] for j,pair in D.items())
            return {i for i in V if X[i]}
        self.witness=witness
        print("input",name,len(self.label),len(W),len(L),len(self.W),len(self.F),dict(w))
if __name__=="__main__":
    for name in ["base","ground"]:
        z=Data(name)
        print(Counter(x.bit_count() for x in z.F),Counter(z.W.values()))
