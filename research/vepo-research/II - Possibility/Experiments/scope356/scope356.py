from fixed353 import *
from key356 import variant
from derive348 import discover
from source_ordinal import injective
def cases():
    A,M,B=load(sys.argv[1])
    P,V,S,C,Q=structure(A,B,Work())
    X,T,R=stage(A,B,P,V,S,C,13,Work())
    injective(S,len(V),Work())
    U=[list(row)for row in T];p=X[-1]
    a,b=[j for j,(g,buf)in enumerate(U[p])if g==1399]
    U[p][b]=(len(X)+1,U[p][b][1])
    injective(U,len(X)+1,Work())
    for step,D,base,extra in [(V,S,C,set()),(X,T,R,{(-len(X),1399)})]:
        for key in ['global','omit','filter','package','file']:
            w=Work()
            rules=sorted(set(variant(A,B,P,D,w,key))|extra)
            if key=='global':assert rules==list(base)
            assert w['omitted']==int(key=='omit')
            rep,red=quotient(set(range(1,len(step)+1)),rules,Work())
            L=defaultdict(set)
            for i,p in enumerate(step,1):L[rep[i]].add(p)
            yield key,step,rules,rep,red,L,w['obligations'],set(rules)-set(base),set(base)-set(rules)
if __name__=='__main__':
    for key,step,rules,rep,red,L,n,gain,loss in cases():
        lower=max(map(len,L.values()))
        print('case',len(step),key,n,len(rules),len(gain),len(loss),len(L),len(red),lower,sorted(sorted(v)for v in L.values()if len(v)>1),flush=True)
        if key=='omit':print('removed',sorted(loss))
        for k in range(lower,9):
            w=Work()
            try:T=discover(L,red,w,k)
            except (OverflowError,ValueError)as e:
                print('open',k,w['read'],str(e),flush=True)
                continue
            print('upper',k,len(T),w['read'],w['passes'],w['rounds'],flush=True)
            break
