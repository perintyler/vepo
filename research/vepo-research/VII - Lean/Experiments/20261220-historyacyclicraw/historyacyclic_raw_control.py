"""A single hidden deletion that changes only the pair at zero fresh budget."""
from historyboth_entry_control import view
from forkexit_family_control import observe


def path(*nodes):
    return list(zip(nodes,nodes[1:]))


def deletion():
    g=path(0,3,4,5,6,7,1,8,9,2)+path(0,10,11,12,2)+[(0,13)]
    return g+[(13,2)],g


def run(where,build=False):
    h,g=deletion()
    assert set(h)-set(g)=={(13,2)} and not set(g)-set(h)
    assert observe(h,[0,1])==([0],(5,2),None)
    assert observe(g,[0,1])==([0],(6,1),None)
    for x,y,c in [(0,1,2),(1,0,1)]:
        assert view(h,[x,x,y])==view(g,[x,x,y])==([0],c,None)
    e=[(14,1)]
    assert view(h+e,[14,14,0])==([14,0],1,2)
    assert view(g+e,[14,14,0])==([14,0],1,1)
    e=[(14,0)]
    assert view(h+e,[14,14,1])==view(g+e,[14,14,1])
    print("hidden deletion, unchanged weighted winners, only one orientation exposes the pair")
