"""Two disallowed witnesses can be necessary even with one permitted class."""
from historyviewminimum_lower_control import check


def run(where,build=False):
    assert check(where,[([0,1,2],[0,1,1],[0,1,2],1),
                        ([0,1,2,3],[0,1,2,3],[0,1,2,2],3),
                        ([0,1,2],[0,1,1],[0,1,2],0)])==[3,4,0]
