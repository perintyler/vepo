from local685 import *
def classify(t,S):
    needed=set(t.seed)
    examples={}
    for i in sorted(S-t.seed):
        bad=t.test(t.U-{i})
        if bad:needed.add(i)
    print("pins",len(needed),sorted(needed),dict(t.w))
    return needed
def oracle(t,V):
    a=t.a
    sub=Task.__new__(Task)
    import copy
    b=copy.copy(a)
    b.F={r for r in a.F if scope(r)<=V}
    b.B={r for r in a.B if scope(r)<=V}
    sub.a=b
    sub.goal=t.goal
    sub.seed=t.seed
    sub.w=Work()
    sub.U={i for i in t.U if scope(a.obs[i])<=V and scope(a.obs[i])}
    return sub
if __name__=='__main__':
    t=task()
    V=sizes(t.a)[0]
    sub=oracle(t,V)
    needed=classify(t,sub.U)
    sub.seed=needed
    S,C,w=optimize(sub,True)
    print("upper",len(S),sorted(S-needed),len(C),dict(w))
    print('cuts',sorted(map(sorted,C)))
