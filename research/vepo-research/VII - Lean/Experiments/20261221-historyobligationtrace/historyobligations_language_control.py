"""Compare preview trees with arbitrary observed transition systems."""
from historyobligations_graph_control import test,product
from historypreview_compare_control import language,game,tree


def graph(ts,d):
    roots,out=tree(ts,d)
    ids={a:i for i,a in enumerate(roots|set(out)|{b for row in out.values() for b in row})}
    edges=[(ids[a],*b[0][-1],ids[b]) for a,row in out.items() for b in row]
    return len(ids),edges,[ids[x] for x in roots]


def run(where,build=False):
    ts=language((1,0,(0,0)),(0,1),3)
    count=0
    for l,d in product([ts,{((0,True),)},{((None,True),)},set(),{((1,False),(1,True))}],range(4)):
        for slots in range(3):
            cap=(slots,0,(0,0))
            assert test(*graph(l,d),cap)==game(l,d,cap)
            count+=1
    print(count,"languages including infeasible cold and error hits")
