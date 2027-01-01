from cover360 import inputs,regions,breadth,Work,Counter,replay,refine
from anchor358 import eliminate
from derive348 import discover
def start():
    return [(1 if t>0 else -1,{abs(t)})for t in [-1247,-211,-125,122,205,1240,1427,1599,-1426,-1623,-213]]
def certify(L,R,U,plan,w):
    w.charge('trials',1,2000)
    try: B,C=replay(L,R,2,plan,w)
    except AssertionError:return False
    return all(breadth(t,L)<=2 for t in regions(U&B,C,w))
def price(plan,rep):
    cost=Counter(rep.values())
    return sum(cost[v]for s,t in plan for v in t)
def show(plan,rep):
    return [[s*i for i in sorted(T)]for s,T in plan]
def trim(L,R,rep,U,T):
    w=Work()
    assert certify(L,R,U,T,w)
    for j in reversed(range(len(T))):
        P=T[:j]+T[j+1:]
        if certify(L,R,U,P,w):T=P
    print('groups',price(T,rep),len(T),w,flush=True)
    for j in reversed(range(len(T))):
        for v in sorted(T[j][1]):
            s,A=T[j]
            P=T[:j]+([(s,A-{v})]if A!={v}else [])+T[j+1:]
            if certify(L,R,U,P,w):T=P
    print('single',price(T,rep),len(T),w,flush=True)
    return T
def test(L,R,rep,U,F):
    prefix=start()
    V,C=replay(L,R,2,prefix,Work())
    print("regions",[(sorted(r),breadth(r,L))for r in regions(V&U,C,Work())])
    print("conflicts",[c for c in C if -206 in c])
    wk=Work()
    A,Q,T=eliminate({i:L[i]for i in V},C,2,(1,-1),wk)
    assert not Q and not A
    plan=prefix+T
    w=Work()
    lo=len(prefix);hi=len(plan)
    while hi>lo+1:
        mid=(lo+hi)//2
        if certify(L,R,U,plan[:mid],w):hi=mid
        else:lo=mid
    print("prefix",hi,price(plan[:hi],rep),wk,w,flush=True)
    P=trim(L,R,rep,U,plan[:hi])
    print("final",price(P,rep),show(P,rep),flush=True)
    w=Work()
    B,C=replay(L,R,2,P,w)
    print("remaining",len(B),len(C),w)
    L2={v:L[v]for v in B}
    w=Work()
    try:tests=discover(L2,C,w,2)
    except (ValueError,OverflowError)as e:
        print("open",e,w)
        A,T=refine(L2,C,Work(),2,set(B),set())
        print("still",[(len(p),breadth(p,L))for p in regions(A,C,Work())])
    else:print("universal",len(tests),w)
if __name__=='__main__':test(*inputs())
