from median538 import *
from attached_ordinal import Attached,read_snapshot,REFS,observe,invert,satisfies,lift,fingerprint

def main():
    N,M,L=load()
    old,new=map(read_snapshot,REFS)
    a=Attached(old,new)
    assert a.mapping==data()[0] and a.total==N
    for ignored in [set(),set(M)-a.source]:
        base,target,count,x,bounds=solve(N,M,L,ignored,Work())
        assert all(satisfies(c,x) for c in a.clauses)
        witness=lift(a.atlas,{i:x[i] for i in a.source},a.archive)
        image=observe(a.atlas.paths,a.atlas.materialize(witness),Work())
        ordinal=a.rank(image)
        assert a.select(ordinal)==(image,witness)
        print('optimal',len(ignored),ordinal,fingerprint(image),len(image),sum(map(len,image.values())),log2(count))
        for state in [old,new]:
            files=observe(a.atlas.paths,state,Work())
            y,_=invert(a.atlas,files,a.source,a.rules,a.archive,Work())
            for i,r in a.gates.items():y[i]=satisfies(r,y)
            assert all(satisfies(r,y) for r in a.clauses)
            loss=sum(N-k if y[i] else k for i,k in M.items() if i not in ignored)
            print('endpoint',len(files),loss/N)
    for p,stream in zip(a.atlas.paths,a.atlas.streams):
        for g,b in stream:
            if g and a.atlas.rep[abs(g)] in {970,1092}:
                print('switch',p,g,len(b),b[:60])
if __name__=='__main__':main()
