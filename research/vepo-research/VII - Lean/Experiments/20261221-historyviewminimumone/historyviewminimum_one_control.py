"""One extra input and a shorter solution outside a trusted reference."""
from historyviewminimum_lower_control import check


def run(where,build=False):
    f=[0,0,1,1]
    g=[0,1,2,3]
    assert check(where,[([0,2,3],f,g,1),([0,1,2,3],f,g,1),
                        ([0,1,2],[0,1,2],[0,1,1],3)])==[3,2,3]
