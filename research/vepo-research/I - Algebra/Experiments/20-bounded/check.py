from collections import Counter
from itertools import combinations, combinations_with_replacement, product
from ancestor_color import Kind, World, score
from test_ancestor_color import family, replay
from shortest import shortest


def true_min(a,b,I,expect,expand=True):
    witness=shortest(a,b,I)
    actual=sum(x for _,x,_ in witness[0]) if witness else None
    assert actual==expect,(actual,expect,witness)
    if witness and expand:
        assert replay(a,I,witness)!=replay(b,I,witness)
    return actual


def tiny():
    I=[1,2]
    kinds=[Kind(i) for i in range(2)]+[Kind(i,1-i,k) for i in range(2) for k in range(4)
                                       if i==0 or k]
    cases=[(n,([(t,1,0) for t in word],None)) for n in range(2,5)
           for word in combinations_with_replacement(kinds,n)]
    cases.extend([(2,([(Kind(0),1,0),(Kind(1),1,0)],(k,c)))
                  for k in range(6) for c in (0,1)])
    worlds=[]
    for a,b,c in product(range(2),repeat=3):
        w=World({0:(),1:(0,)*a,2:(0,)*b+(1,)*c},{0:1,1:0,2:1})
        worlds.append((w,[replay(w,I,x) for _,x in cases]))
    hist=Counter()
    for (a,r),(b,s) in combinations(worlds,2):
        expect=min((n for (n,_),p,q in zip(cases,r,s) if p!=q),default=None)
        hist[true_min(a,b,I,expect)]+=1
    print('tiny',len(cases),len(cases)*sum(hist.values()),dict(hist),flush=True)


def powerset(n):
    return [s for k in range(n+1) for s in combinations(range(n),k)]


def covers():
    hist=Counter()
    for sets in product(range(8),repeat=3):
        best=min((len(choice) for choice in powerset(3) if all(
            any(sets[i]>>j&1 for i in choice) for j in range(3))),default=None)
        padded=sets+(8,)
        parents={j:() for j in range(5)}
        tips=list(range(5,9))
        for t,bits in zip(tips,padded):
            parents[t]=tuple(j for j in range(4) if not bits>>j&1)+(4,)
        colors=dict.fromkeys(parents,0)
        a,b=World(parents,colors),World(parents,{**colors,4:1})
        feasible=[]
        for subset in powerset(4):
            if len(subset)<2:
                continue
            rows=[(Kind(i),1,0) for i in subset]
            if score(a,tips,rows)!=score(b,tips,rows):
                feasible.append(len(rows))
        expect=best+1 if best is not None else None
        assert min(feasible,default=None)==expect
        if not hist[expect]:
            true_min(a,b,tips,expect)
        hist[expect]+=1
    print('covers',sum(hist.values())*11,dict(hist),flush=True)


def difficult():
    for k,m,minimum in [(2,3,4),(3,3,11)]:
        a,I=family(k,m)
        b=World(a.parents,{**a.colors,k:1})
        true_min(a,b,I,minimum)
        print('recurrence',k,m,minimum,flush=True)
    a=World({1:(0,),0:()},{0:0,1:0})
    true_min(a,World(a.parents,{0:1,1:0}),[1],None)
    true_min(a,World(a.parents,{0:0,1:1}),[1],2)
    left=World({0:(-1,),2:(-1,),-1:()},{0:0,2:1,-1:1})
    right=World({0:(1,),2:(1,),1:()},{0:0,2:1,1:1})
    assert true_min(left,right,[0,2],2)==2
    true_min(a,a,[],None)
    print('extra controls passed')

if __name__=='__main__':
    assert __debug__
    tiny()
    covers()
    difficult()
