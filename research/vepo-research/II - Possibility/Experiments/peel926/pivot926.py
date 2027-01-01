from peel926 import *
from route_components import representatives

def check(bits,weights,local,target,outside):
    selected=[]
    for r,a,t in local:
        if r<=target and not t&outside:
            eligible=a&target
            if not eligible:return None
            selected.append((r,eligible))
    from itertools import product
    best=None
    count=0
    for choice in product(*(list(product(sorted(r),sorted(a))) for r,a in selected)):
        count+=1
        assert count<=1000
        rep=representatives(target,[(-j,i) for i,j in choice],Budget())
        total=Counter()
        for i in target:total[rep[i]]+=weights[i]
        w=max(total.values(),default=0)
        if best is None or w<best[0]:best=(w,choice)
    return best[0],count,best[1]
def test():
    rows=[({1},{2,3},set()),({2},{1},set())]
    t={1,2,3}
    assert check(t,dict.fromkeys(t,1),rows,t,set())[:2]==(1,2)
    assert check(t,dict.fromkeys(t,1),rows,{1,2},set())[0]==2
    # Restricted paths are legal under a complete choice DAG.
    for peak,h in [(1,2),(1,1)]:
        assert check(t,{1:1,2:1,3:h},rows,t,set())[0]==max(peak,h)
if __name__=='__main__':
    test()
    z,f=src('both')
    w=Budget()
    a,b,k,g,rules,weights=prepare(z,f,w)
    for bits in components(weights,rules,w):
        if sum(weights[i] for i in bits)<=k:continue
        l,h=contexts(bits,rules,w)
        for side in [l,h]:
            ext=set().union(*(t for r,a,t in side))
            print(json.dumps(check(bits,weights,side,bits,ext)))
