from midpoint398 import *
from mass373 import prior,partition,DIRECTORY
from ordinal_diagram import address,compile_index
from detour import EARLY,LATE
from random import Random
def sample():
    r=Random(399);rep,R=prior()
    sizes=json.loads(DIRECTORY.read_bytes())
    picks=[r.randrange(sum(sizes))for i in range(384)]
    w=Work();offset=0;X={}
    for j,(_,U,C,O) in enumerate(partition(set(rep.values()),R,w)):
        S=[(i,k-offset)for i,k in enumerate(picks)if offset<=k<offset+sizes[j]]
        offset+=sizes[j]
        if not S:continue
        t=Work();I=compile_index(set(O),C,O,t)
        assert I[0]==sizes[j];w.charge('apply',t['apply'])
        for i,k in S:
            model=address(I,k,w)
            model.update({abs(x):x>0 for x in U})
            A={v for v in rep if model[rep[v]]}
            if EARLY in A:A.add(LATE)
            X[i]=A
        del I
        print('draw',j,len(S),flush=True)
    print("sampling",w)
    return [(X[i],X[i+1])for i in range(0,len(picks),2)]
def repair(A,F,b,w):
    freq=Counter(abs(i)for c in F for i in c)
    todo=[set()]
    while todo:
        w.charge('nodes',1,50000)
        U=units(F,todo.pop(),w)
        if U is None:continue
        X={i for i in A if i in U or -i not in U and i in b}
        best=None
        for c in F:
            w.charge("probe",len(c))
            if any((abs(x)in X)==(x>0)for x in c):continue
            live=[x for x in c if -x not in U]
            assert len(live)>=2
            if best is None or len(live)<len(best):best=live
        if best is None:return X
        x=min(best,key=lambda i:(-freq[abs(i)],abs(i)))
        todo.extend([U|{-x},U|{x}])
def runall():
    V,C,rep,R,L=data();W=Counter(rep.values());H=targets()
    proof=Work();T=discover(L,R,proof,width=2,hints=HINTS,forbidden=H,augment=True)
    menu=[g for g in library(L,L,T)if files(g,L)<=2]
    masks=mask_table(L,menu)
    groups=defaultdict(set)
    for i,v in rep.items():groups[v].add(i)
    def lift(r):return set().union(*(groups[i]for i in r))
    labels={i:{v}for i,v in enumerate(V,1)}
    X=sample()
    w=Work();priorw=Work();stop=False;sn=0;agree=0;z=0;baseline=0
    stats=Counter()
    for j,(x,y)in enumerate(X):
        a,b=({rep[i]for i in raw}for raw in [x,y])
        assert lift(a)==x and lift(b)==y and valid(x,C)and valid(y,C)
        hits=[i for i,h in enumerate(H)if h<=a^b]
        if not hits:
            k=0;u=b
        else:
            k,G=infer(L,R,H,W,a,b,'learn',w)
            A,F=formula(L,R,H,W,a,b,G,w)
            t=w['nodes']
            p=repair(A,F,b,w)
            print("unsafe",j,hits,k,len(A),len(F),p is not None,w['nodes']-t,flush=True)
            if z<8000000:
                status,cost=z3(A,F);z+=cost;sn+=1
                if status!='unknown':
                    agree+=1;assert (status=='sat')==(p is not None)
            if not stop:
                try:
                    priorp=dpll(A,F,b,priorw)
                    assert (priorp is not None)==(p is not None)
                    baseline+=1
                except OverflowError:stop=True
            if p is None:
                stats['open']+=1;continue
            u=p|(a-set(A))
        assert valid(u,R)and sum(W[i]for i in (u^a)&(u^b))==k
        stats['unsafe'if hits else 'safe',k]+=1
        for left,right in [(a,u),(u,b)]:
            if left==right:continue
            D,Q=project(left,right,R)
            assert not any(h<=D for h in H)
            steps=splice(D,Q,L,menu,masks,w,width=2)
            assert all(files(e,L)<=2 for e in steps)
            verify_route(*project(lift(left),lift(right),C),list(map(lift,steps)),labels)
    print("result",stats)
    print("charge",w)
    print("prior",baseline,stop,priorw)
    print("z3",z,sn,agree)
if __name__=='__main__':runall()
