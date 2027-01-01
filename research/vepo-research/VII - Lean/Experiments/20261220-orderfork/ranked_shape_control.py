"""Check the column classification against direct graph scores."""
from itertools import product
from range_order_control import answer
from ranked_controls import execute


def graph(ids,b,i):
    return [(x,i) for x in ids] if i<b else []


def packet(a,b,t,k):
    return ([(t,a),(t+1,b),(t+2,a)]+[(t+z+2,t+z+1) for z in range(1,k+1)]
            +[(t+k+3,t+1),(t+k+3,t+k+2)])


def cols(ids,xs):
    return ({tuple(i==a for i in xs) for a in xs} |
            {tuple(a<=i for i in xs) for a in ids} |
            {(False,)*len(xs),(True,)*len(xs)})


def run(where,build=False):
    ids=[1,3,5]
    xs=[0,2,4,6]
    types=cols(ids,xs)
    all_seen=set()
    cnt=0
    for k in range(4):
        ext=packet(3,1,6,k)
        for length in range(2,4):
            for w in product([1,3,5,6,7,9+k],repeat=length):
                ys=[answer(graph(ids,6,i)+ext,w) for i in xs]
                for target in range(6):
                    col=tuple(bool(y and y[1]==target) for y in ys)
                    assert col in types
                    all_seen.add(col)
                    cnt+=1
    assert (True,False,True,False) not in types
    src="".join(f"example : graph {ids} 6 {i} = {graph(ids,6,i)} := by decide +kernel\n" for i in xs)
    assert execute(where,src)==[]
    print(cnt,"columns,",len(all_seen),"observed patterns within",len(types),"allowed shapes")
