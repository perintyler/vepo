from proof548 import *
from last543 import z3,lit,soft as weights
from fixed542 import objective
from preference_cores import conflict

def problem():
    a,F,C,T,W,base=instance()
    R,P=data()
    C=C+R+[c for c,r in rules()]
    return a,F,C,T,W,base

def main():
    a,F,C,T,W,base=problem()
    w=Work()
    groups=discover(C,T,list(range(len(T))),w)
    bound=base+sum(min(W[i] for i in c) for c in groups)
    print('groups',len(groups),bound/a.total,groups,dict(w))
    Z=certify(C,T,W,groups,a.source|a.gates.keys(),w)
    print('attained',Z is not None,dict(w))
    ts=[(f'(and {lit(r)} {lit(g)})',b*(2*v-a.total)) for p,t,r,g,b,v in F]
    status,x=z3('direct',a.source|a.gates.keys(),C,weights(ts))
    if x:
        score=objective(F,a.total,x)
        print('cost',score,score/a.total,(score-bound)/a.total)
        y=x|{TRUE:True}
        print('loss',[j for j,t in enumerate(T) if not all(satisfies(c,y) for c in t)])
if __name__=='__main__':main()
