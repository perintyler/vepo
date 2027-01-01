from main714 import *
from effect_prices import witness
def local(args):
    x,B,F,D,K=args
    family=EffectFamily(*args)
    z,v=copy(family.diagram,family.root)
    parts=factor(z,v,Work())
    base=set()
    for i in parts:
        base.update(z.select((i,0),0)[0])
    for i in sorted(parts):
        if z.sizes[i]<=2:continue
        variables=sorted({z.nodes[j][0] for j in z.reachable((i,0))})
        print("scope",[(j,K[j]) for j in variables])
        for k in range(z.sizes[i]):
            d,fee=z.select((i,0),k)
            goal=(base-set(variables))|d
            rank,f=z.rank(v,goal)
            cost,u,y,w=witness(*args,goal,f)
            print("local",sorted(d),fee,rank,cost,sorted(j for j in x if x[j]!=u[j]),sorted(j for j in x if u[j]!=y[j]))
if __name__=='__main__':local(data("double"))
