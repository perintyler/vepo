from formula636 import formulas
from repair636 import inspect_cases
from price_pruning import refuted,TRUE
from order_blocks import Work
from itertools import product
from pathlib import Path
from hashlib import sha256
def guards():
    assert sha256((Path(__file__).parent.parent/'seams636'/'scan.log').read_bytes()).hexdigest()=='78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca'
    return inspect_cases()
def holds(x,t):return abs(t)==TRUE and t>0 if abs(t)==TRUE else x[abs(t)]==(t>0)
def valid(x,C):return all(any(holds(x,t) for t in c) for c in C)
def labels(x,D):return {j for j,pair in D.items() if all(holds(x,t) for t in pair)}
def transition(x,plan):
    x=x.copy()
    for c,t in plan:
        if not valid(x,[c]):
            assert t in c
            x[abs(t)]=t>0
    return x
def bad(C,D,c,t,w):
    condition=tuple(-u for u in c)
    w.charge('scanned',len(C)+len(D))
    for clause in C:
        if -t in clause and t not in clause:
            yield condition+tuple(-v for v in clause if v!=-t)
    for pair in D.values():
        if (t in pair)!=(-t in pair):
            yield condition+tuple(v for v in pair if abs(v)!=abs(t))
def choices(C,D,c,w,unit):
    pivots=[0]+list(c) if unit else list(c)
    ans=[]
    for t in pivots:
        tests=list(bad(C,D,c,t,w)) if t else [tuple(-l for l in c)]
        w.charge('tests',len(tests),200000)
        w.charge('cells',sum(map(len,tests)),2000000)
        if all(-TRUE in test or any(-u in test for u in test) for test in tests):
            ans.append(t)
        elif unit and all(refuted(C,tests,w)):
            ans.append(t)
    return ans
def plan(C,D,G,w,unit):
    seq=[]
    left=G.copy()
    while left:
        for c in left:
            cand=choices(C+[k for k,t in seq],D,c,w,unit)
            if cand:
                used={t for _,t in seq}
                t=min(cand,key=lambda t:(t!=0,t not in used,abs(t),t))
                seq.append((c,t))
                left.remove(c)
                break
        else:break
    return seq,left

def tiny():
    # Sol's example. Repairing both clauses using x is invalid.
    w=Work()
    assert 1 in choices([],{},(1,2),w,True)
    assert -1 not in choices([(1,2)],{},(-1,),w,True)
    assert not choices([],{0:(1,2)},(1,),w,True)
    assert choices([(-2,)],{0:(1,2)},(1,),w,True)==[1]
    assert choices([],{0:(1,-1)},(1,),w,True)==[1]
    U=[(1,),(-1,),(2,),(-2,),(1,2),(-1,2),(1,-2),(-1,-2)]
    A=[dict(enumerate(bits,1)) for bits in product([False,True],repeat=2)]
    n=k=0
    for c,h,g,d in product(U,repeat=4):
        C=[c]
        D={1:d}
        G=[h,g]
        for unit in [False,True]:
            seq,left=plan(C,D,G,w,unit)
            n+=1
            if left:continue
            for x in A:
                if valid(x,C):
                    y=transition(x,seq)
                    assert valid(y,C+G) and labels(y,D)==labels(x,D)
                    assert transition(y,seq)==y
                    k+=1
    print('tiny',n,k,dict(w))
if __name__=='__main__':
    tiny()
    laws=guards()
    for pair,V,C,E,D,M in formulas():
        G=laws[pair]
        if not G:continue
        for j,F in enumerate([C,C+E]):
            for unit in [False,True]:
                w=Work()
                seq,left=plan(F,D,G,w,unit)
                print("plan",*pair,j,int(unit),seq,'left',left,'changes',len({abs(t) for _,t in seq}-{0}),dict(w))
                for m in M:
                    x={i:i in m for i in V}
                    assert valid(x,F+G) and transition(x,seq)==x
