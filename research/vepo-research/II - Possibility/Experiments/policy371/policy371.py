from adaptive370 import *
def test(L,R,P,D,drop,w):
    facts=units(R,{-x for x in D},w)
    assert facts
    try:B,Q=simplify(L,R,remove(P,drop),facts,w)
    except ValueError:
        print('invalid',D,drop);return False
    hints={frozenset(t)&set(B) for t in HINTS if len(set(t)&set(B))>1}
    wk=Work()
    A,F=refine(B,Q,wk,2,set(B),hints)
    w.charge('total',wk['read'])
    print('try',D,drop,len(facts),len(B),len(Q),len(F),wk['read'],len(A),breadth(A,B),flush=True)
    return breadth(A,B)<=2
def run():
    V,C,rep,R,L=data();P=plan(1534);H=[x for row in P for x in row]
    w=Work();cases=contexts(H,R,w)
    todo=set(cases)
    rules=[((122,),[1247,1240]),((-1247,),[1599])]
    rules+=[(D,drop)for D in [(122,-1247),(122,1240),(122,206),(122,-211),(122,205),(122,217),(122,1534),(122,1599)]for drop in [[1247,1240]]]
    rules+=[((x,),[1599])for x in [1534,-211,205,1240,1599]]
    rules+=[(m,d)for m,d in zip(cases,[[1247,1240],[1599],[1247],[1247],[1247],[1247],[1599],[1247],[1240],[1247]])]
    chosen=[]
    for D,drop in rules:
        hit={m for m in todo if set(D)<=set(m) and len(set(map(abs,m))-set(drop))<=7}
        if not hit:continue
        if test(L,R,P,D,drop,w):
            chosen.append((D,drop))
            todo-=hit
        if not todo:break
    print('coverage',chosen,sorted(todo),w)
if __name__=='__main__':run()
