"""Compare a private-relay probe with a shortcut using a comparable sibling."""
from itertools import permutations
from range_sheet_control import distances
from ranked_controls import execute
from ranked_shape_control import answer, graph, packet, cols


def run(where,build=False):
    ids=[1,3,5]
    xs=[0,2,4,6]
    seen=set()
    src=""
    total=0
    for t in [6,100]:
        for a,b in permutations(ids,2):
            for k in [0,2,3]:
                ext=packet(a,b,t,k)
                w=[t,t+k+3]
                winners=[answer(graph(ids,6,i)+ext,w) for i in xs]
                wanted=[min((k+3,a),(5,i)) if i<6 else (k+3,a) for i in xs]
                assert winners==wanted
                for target in range(6):
                    seen.add(tuple(y[1]==target for y in winners))
                if t==6 and a==3 and b==1:
                    for i,(score,key) in zip(xs,winners,strict=True):
                        src+=f"example : choose (book {graph(ids,6,i)+ext} {w}) {w} = some ({key},{score}) := by decide +kernel\n"
                total+=len(xs)
    assert seen==cols(ids,xs)
    # An old edge a to b makes a direct old sibling reachable from the chain.
    old=[(3,1)]
    direct=old+[(6,3),(7,6),(8,7),(9,1),(9,8)]
    assert 1 in distances(direct,8)
    good=old+packet(3,1,6,2)
    assert 7 not in distances(good,10) and 10 not in distances(good,7)
    assert execute(where,src)==[]
    print(total,"probe scores, twelve kernel winners, all",len(seen),"shapes, direct sibling unsafe")
