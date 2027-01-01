from ret573 import *
from ordinal_diagram import compile_index,min_fill
def failed(C,T,w):
    K=C+[c for item in T for c in item]
    fixed,rows=simplify_units(K,w)
    candidates=sorted(set(abs(i) for row in rows for i in row))
    for t in candidates:
        if simplify_units(rows+[(t,)],w) is not None:continue
        if simplify_units(rows+[(-t,)],w) is not None:continue
        print('both',t)
        return t
    return None
def main():
    p,R,info,rules,C,alarms,J=info573()
    print('donor retained',[sum(r.target[j] for j in J) for r in R])
    T=[soft(*p.chunks[j][2:4],True) for j in J]
    w=Work()
    V=p.a.source|p.a.gates.keys()
    t=failed(C,T,w)
    if t:
        def why(k,S):return conflict(C+[(k,)],T,sorted(S),w)
        S=why(t,range(len(T)))|why(-t,range(len(T)))
        for i in sorted(S):
            a=why(t,S-{i});b=why(-t,S-{i})
            if a is not None and b is not None:S=a|b
        print('unsat',[J[j] for j in S])
    else:
        A=C+[c for item in T for c in item if c!=(TRUE,)]
        K=p.chunks
        n=p.a.total
        T=[soft(r,g,2*v>n) for _,_,r,g,b,v in K if 2*v!=n]
        W=[b*abs(2*v-n) for *_,b,v in K if 2*v!=n]
        Q,v,k,y=refine(A,T,W,w)
        print('initial',k,len(y))
        fixed,I=extensions(V,A,T,y,w)
        print('count',I[0])
        B=[t for i,t in enumerate(T) if i not in y]
        print('failed unpaid',failed(A,B,w))
        if k==2:
            print('other')
            solve(p,A,True)
    print(dict(w))
if __name__=='__main__':main()
