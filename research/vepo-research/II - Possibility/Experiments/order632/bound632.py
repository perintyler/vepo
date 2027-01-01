from opt632 import *
import favor632
def nofour(L,w):
    U=union(L)
    clauses=[(b,t) for b in L for t in sorted(L[b])]
    def impossible(S,free):
        w.charge("search",1,200000)
        while True:
            w.charge("scan",len(clauses))
            obligations={}
            for b,t in clauses:
                if not (b|t)&S:
                    obligations[b]=t
            if not obligations:return False
            T=U^union(obligations)
            if S==T:break
            S=T
        if not free:return True
        # Any closed set under the selected witnesses needs a pre-read.
        def closed(seed):
            Z=seed
            while True:
                w.charge('grow',Z.bit_count())
                more=union(obligations[t] for t in bits(Z))
                if not more&~Z:return Z
                Z|=more
        smallest=min(map(closed,obligations),key=int.bit_count)
        return all(impossible(S|t,free-1) for t in bits(smallest))
    return impossible(0,4)
def check():
    data=findings()
    left,right,key,W,o,x,y,program,diag=data
    U=union(o)
    M=peel(diag,U,False)
    L=links(diag,M,Work())
    forced=strict(*data,L,Work())
    w=Work()
    assert nofour(forced,w)
    print("lower",dict(w))
if __name__=="__main__":check()
