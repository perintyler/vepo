"""Check marked additions and the zero-preview obstruction."""
from historycoldreset_labels_control import product,assignment,valid,cuts


def compare(a,b,d):
    count=negative=0
    events=[(a,False),(b,False),(a,True),(None,False)]
    for t in product(events,repeat=2):
        for labels in product(range(2),repeat=3):
            seen,g=assignment(t,d,labels)
            for u in product([None,a,b],repeat=2):
                if not valid(t,d,g,u):
                    continue
                for extra in product(events,repeat=2):
                    support=all(not hit or v in seen for v,(_,hit) in zip(cuts(extra,d),extra))
                    ok=valid(extra,d,g,u)
                    assert not ok or support
                    if d:
                        assert ok==support
                    negative+=support and not ok
                    count+=1
    return count,negative


def run(where,build=False):
    for d in range(3):
        c,z=compare(0,1,d)
        assert bool(z)==(d==0)
        print(d,"preview depth,",c,"old policy applications,",z,"support false positives")
