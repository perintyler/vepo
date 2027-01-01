"""Check old reach independently of the winner on the unfiltered pair."""
from itertools import permutations,product
from historyboth_entry_control import short,double,schedules,view,oid
from historyshape_probe_control import faces
from range_order_control import answer,distances


def key(g,w):
    reach=[j in distances(g,i) for i in [0,1] for j in [0,1]]
    answers=[]
    for face in faces(w):
        labels=list(dict.fromkeys(face))
        for vals in product([0,1],repeat=len(labels)):
            f=dict(zip(labels,vals,strict=True))
            answers.append(oid(answer(g,[f[i] for i in face])))
    return reach,answers


def run(where,build=False):
    long=short+[(0,3),(3,4),(4,1)]
    assert key(short,[0,1])[1]==key(long,[0,1])[1]
    assert view(short,[0,1])[0]!=view(long,[0,1])[0]
    graphs=[short,double,long,[],[(1,0)],[(0,1)]]
    tests=0
    for w in [[0,1],[0,0,1],[0,1,2],[0,1,0,2]]:
        def signature(g):
            return [view(g+edges,[p[i] for i in w]) for edges in schedules()
                    for p in permutations([0,1,5,6,7],len(set(w)))]
        table=[signature(g) for g in graphs]
        for i,g in enumerate(graphs):
            for j,h in enumerate(graphs):
                assert (key(g,w)==key(h,w))==(table[i]==table[j])
                tests+=1
    print(tests,"key comparisons, reach-only control separated")
