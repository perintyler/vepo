from construct385 import *
from mass373 import prior,partition,DIRECTORY
from ordinal_diagram import address,compile_index
from direct_route import library,project,mask_table,splice,verify_route
from detour import EARLY,LATE,valid
from random import Random
from collections import Counter
import json
def states():
    r=Random(385)
    rep,R=prior()
    sizes=json.loads(DIRECTORY.read_bytes())
    costs=Work()
    for j,(path,F,C,O)in enumerate(partition(set(rep.values()),R,Work())):
        w=Work();I=compile_index(set(O),C,O,w)
        costs.charge("apply",w['apply'])
        assert I[0]==sizes[j]
        ranks=[r.randrange(I[0]-1),r.randrange(I[0])]
        ranks.append(ranks[0]+1)
        X=[]
        for k in ranks:
            model=address(I,k,costs)
            model.update({abs(x):x>0 for x in F})
            S={v for v in rep if model[rep[v]]}
            if EARLY in S:S.add(LATE)
            X.append(S)
        del I
        yield X
    print("index",costs)
def run():
    X={0,4,7}
    assert 4 in X and min((7^i).bit_count()for i in X-{7})==2
    B=targets();V,C,rep,R,L=data()
    T=discover(L,R,Work(),width=2,hints=HINTS,blocked=B,augment=True)
    menu=[t for t in library(L,L,T)if files(t,L)<=2]
    masks=mask_table(L,menu)
    locations={i:{v}for i,v in enumerate(V,1)}
    rows=list(states());w=Work();counts=Counter()
    for j,(a,b,c)in enumerate(rows):
        for case,e in [('random',b),('next',rows[(j+1)%len(rows)][0]),('near',c)]:
            assert valid(a,C)and valid(e,C)
            x,y=({rep[i]for i in state}for state in (a,e))
            D,Q=project(x,y,R)
            if any(h<=D for h in B):
                counts[case,'abstain']+=1;continue
            steps=splice(D,Q,L,menu,masks,w,width=2)
            lifted=[{i for i in a^e if rep[i]in step} for step in steps]
            assert all(files(step,locations)<=2 for step in lifted)
            verify_route(*project(a,e,C),lifted,locations)
            counts[case,'verified']+=1
            print(j,case,len(D),len(steps),flush=True)
    print(counts,w)
if __name__=='__main__':run()
