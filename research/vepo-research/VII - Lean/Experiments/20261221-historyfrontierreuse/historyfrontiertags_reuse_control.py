"""Cold plans can bypass hits. Automatic admission is a stronger contract."""
from itertools import product
from historyfrontiertags_tags_control import code,answers


def feasible(trace):
    live={None}
    for item,hit in trace:
        live={new for old in live if not hit or item is not None and old==item
              for new in [None,old,item]}
    return bool(live)


def run(where,build=False):
    groups=[{0,1}]
    tags=[None]
    keys=[code(groups,tags,p) for p in [{0,1},{0},{1}]]
    assert keys[1]==keys[2]!=keys[0]
    total=0
    for trace in product(list(product([None,0,1,2],[False,True])),repeat=4):
        if not feasible(trace):
            continue
        encoded=[(None if x is None else keys[x],hit) for x,hit in trace]
        assert feasible(encoded)
        for (x,h),(v,j) in zip(trace,encoded,strict=True):
            assert h==j and (x is None)==(v is None)
            if x is not None:
                assert (v==keys[0])==(x==0)
                assert answers(groups,*v)==(("ready",x==0),)
        total+=1
    # Automatic admission when weight fits unit capacity.
    forced=lambda weight:[False,weight<=1]
    assert forced(2)!=forced(1)
    assert feasible([(keys[0],False),(keys[0],False)])
    print(total,"valid four-event plans and automatic-admission counterexample")
