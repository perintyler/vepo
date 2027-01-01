"""Generate every target image independently and test deletion of one source."""
from historyinterface_cap_control import project
from historysplit_list_control import ratios


def run(where,build=False):
    for d in range(10):
        p=project([list(range(d))],2)
        q=[[0]*r.numerator+[1]*(r.denominator-r.numerator) for r in ratios(d)]
        assert project(q,2)==p
        for j in range(len(q)):
            assert project(q[:j]+q[j+1:],2)<p
    print("all target profiles and individual deletions through nine")
