"""Check both thresholds by exhaustive small continuations and repeated tests."""
from historybranches_structure_control import branches,product
from historyboth_entry_control import view


def run(where,build=False):
    menus=[[]]+[[(3,x) for x in range(3) if mask>>x&1] for mask in range(8)]
    graphs=[branches(1,[b]) for b in [False,True]]
    hits=set()
    count=0
    for j,extra in enumerate(menus):
        for size in range(5):
            for w in product(range(4 if j else 3),repeat=size):
                a,b=(view(g+extra,w) for g in graphs)
                assert a[0]==b[0] and a[2]==b[2]
                if a[1]!=b[1]:
                    hits.add(tuple(extra))
                count+=1
    assert hits=={((3,1),(3,2))}
    print(count,"tests, sole separating parent set is root and leaf")
