from compare655 import *
from test649 import cases,exhaustive
def trial(engine,args,n):
    plan=rename(engine,lambda i:i)
    try:verify(plan,*args,Work())
    except Decline as exc:reason=str(exc)[:72]
    else:reason=''
    mismatch=0
    queries=0
    w=Work()
    for x,answer in exhaustive(n,*args):
        queries+=1
        ref=tuple(sorted((k,tuple(sorted(S))) for k,masks in answer.items() for S in masks))
        actual=full(plan,x,w)
        if actual!=ref:
            mismatch+=1
            assert reason,(args,x,answer,actual)
    return reason,mismatch,queries

if __name__=='__main__':
    K=[('p',(1,),1),('p',(2,),2)]
    E=Frontier([],[(1,2)],{},K)
    for name,F,D,T in [('self',[],{},K),('tie',[],{},[K[0],('p',(2,),1)]),('law',[(-1,3)],{},K),('caller',[],{1:(1,3)},K),('price',[],{},[('p',(1,),3),K[1]])]:
        result=trial(E,(F,[(1,2)],D,T),3)
        assert bool(result[0])==bool(result[1])==(name!='self')
        print(name,result)
    c=Counter()
    for i,(F,G,D,K) in enumerate(cases(5,1200)):
        engine=Frontier(F,G,D,K)
        if engine._indices is None:
            c['no program']+=1
            continue
        choices=[(F,G,D,K),(F+[(1,2,-3)],G,D,K),(F,G,{**D,9:(-1,4)},K),(F,G,D,[(p,r,n+1) for p,r,n in K])]
        args=choices[i%len(choices)]
        reason,mismatch,queries=trial(engine,args,5)
        c[bool(reason),bool(mismatch)]+=1
        c['queries']+=queries
        if not reason:c['accepted queries']+=queries
    print(c)
