"""Raw images can miss a first-occurrence face under a cap."""
from historyinterface_cap_control import project


cases=[([[0,1,2,3]],[[0,0,0,1]]),
       ([[0,0,1,1,2,2,2]],[[0,0,1,1,1,1,1],[0,0,0,1,1,1,1]])]


def run(where,build=False):
    for p,q in cases:
        raw=project(p,2,raw=True)
        source=project(q,2)
        assert raw<=source
        assert project(p,2)-source=={(1,2)}
        print("raw",sorted(raw),"covered, omitted",sorted(project(p,2)-source))
    assert project([[0,1,2]],2)=={(1,1),(1,2)}
