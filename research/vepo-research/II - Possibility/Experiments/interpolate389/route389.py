from interpolate389 import *
from proof384 import targets
from routing_domains import PAIRS,decode,valid,library,mask_table,project,splice,discover,HINTS,files
import json
def bridge(P,a,b):
    G,H,K=P
    def yes(x,S):return (abs(x)in S)==(x>0)
    absent={abs(x)for x in H if not (yes(x,a)or yes(x,b))}
    F=G|{x for x in K if yes(x,a)}
    return (b-set(map(abs,F)))|{x for x in F if x>0},absent
def run():
    V,C,rep,R,L=data()
    B=targets();u,v=1024,952
    P=program(R,u,v,Work());G,H,K=P
    S=set(map(abs,H))
    assert not S&set().union(*B) and all(Counter(rep.values())[i]==1 for i in S)
    assert files({u,v},L)>2 and (-u,v)in R and B[0]=={u,v}
    x,y=[decode(s,rep)for s in json.loads(PAIRS.read_bytes())[0]]
    if u in x:x,y=y,x
    a,b=[{rep[i]for i in r}for r in (x,y)]
    assert {u,v}<=b-a and not any(h<=a^b for h in B[1:])
    z,missing=bridge(P,a,b)
    assert valid(z,R) and v in z and u not in z
    w=Work();T=discover(L,R,w,width=2,hints=HINTS,forbidden=B,augment=True)
    menu=[t for t in library(L,L,T)if files(t,L)<=2]
    M=mask_table(L,menu)
    seen=Counter()
    for i,j in [(a,z),(z,b)]:
        assert not any(h<=i^j for h in B)
        D,Q=project(i,j,R)
        for t in splice(D,Q,L,menu,M,w,width=2):
            assert files(t,L)<=2
            step={k for k in rep if rep[k]in t}
            x=x^step;seen.update(step);assert valid(x,C)
    assert x==y and {k for k,n in seen.items()if n>1}==missing
    print('verified',sorted(missing),len(seen),w)
if __name__=='__main__':run()
