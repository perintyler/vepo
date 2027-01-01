from run628 import inputs628,inputs
from caller_projection import Projection,refine
from caller_frontier import Frontier,tree_order
from nearest_policy import synthesize
from policy_graph import relation
from caller_support import differences,advice,schedule,supports
from order_blocks import Work
from products import bits
from pathlib import Path
from ast import literal_eval
if __name__=="__main__":
    a=Projection(*inputs()[:3])
    b=Projection(*inputs628("ground"))
    labels,W,F,G=refine(a,b)
    w=Work()
    order=tree_order(W,F+G,w)
    x,y=Frontier(order,F,Work()),Frontier(order,G,Work())
    print('frontiers',x.total,y.total)
    solution=synthesize(x,y,W,w)
    diag,H=relation(x,y,W,solution,w)
    expected=next(l.split(' ',2)[-1] for l in (Path(__file__).parent.parent/'movement630/narrow.log').read_text().splitlines() if l.startswith("hist "))
    assert sorted(H.items())==literal_eval(expected)
    print("histogram",len(H),max(H),dict(w))
    w=Work()
    L=differences(diag,order,w)
    seed=advice(L,w)
    O=list(schedule(L,seed,w))
    S=supports(L,seed,O,w)
    print('seed',[min(j for j in labels if labels[j]==i) for i in bits(seed)],sum(t.bit_count() for t in S.values()),dict(w))
