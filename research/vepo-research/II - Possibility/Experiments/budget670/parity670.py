from front669 import *
import source_lift,lift_front,lift_constraints,sys
if '--saved' in sys.argv:
    for m in [source_lift,lift_front,lift_constraints]:
        assert Path(m.__file__).parent==Path.cwd()/'research/possibility'
data=dict(records())
for p,j,V,B,T,D,x,r in samples():
    K=data[p]
    a=lift_front.LiftFront(x,sorted(B|T),D,[(path,(u,v),n) for path,t,u,v,n in K])
    orig=solve3(V,flips(B,T,D,x),K,x,Work())
    assert orig.keys()==a.plans.keys()
    for c,node in orig.items():
        assert node[1]==a.plans[c].count<=512
        expected={select(node,i)&V for i in range(node[1])}
        assert {a.mask(c,i) for i in range(node[1])}==expected
        assert lift_front.support(c,a.plans,a.work)==support(c,orig,Work())
        assert a.best(c)==c
    print('case',p,j,len(a.plans),sum(plan.count for plan in a.plans.values()),dict(a.work))
