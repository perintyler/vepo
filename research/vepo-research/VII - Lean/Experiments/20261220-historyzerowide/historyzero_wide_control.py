"""One mixed source of any width suffices for the wide case."""
from historyzero_key_control import signature
from historyboth_entry_control import short,double


def run(where,build=False):
    ids=[0,1,5,6,7,8]
    graphs=[short,double,[],[(0,1)],[(1,0)]]
    target=[signature(g,[0,1,2],ids) for g in graphs]
    for w in [[0,1],[0,0,1],[0,1,2,3]]:
        src=[signature(g,w,ids) for g in graphs]
        assert all(target[i]==target[j] for i,x in enumerate(src)
                   for j,y in enumerate(src) if x==y)
        print("sufficient",w)
    assert target[2]!=target[3]
    for w in [[],[0],[0,0],[0,0,0]]:
        assert signature(graphs[2],w,ids)==signature(graphs[3],w,ids)
    assert target[0]==target[2]
    assert signature(short,[0,1],ids)!=signature([], [0,1],ids)
    print("nonmixed sources fail, a narrower source can distinguish more")
