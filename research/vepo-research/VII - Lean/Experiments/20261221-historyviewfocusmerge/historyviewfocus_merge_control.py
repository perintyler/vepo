"""Reverse comparisons preserve the exception for constant permitted target keys."""
from historyviewfocus_split_control import compare,queries,ident,adequate


def run(where,build=False):
    compare(queries(True),[ident])
    compare(queries(False),[ident,(0,1,1,1)])
    compare(queries(True),queries(False))
    assert adequate([0,1],ident,(0,1,2,2),1)
    assert not adequate([0,1],ident,(0,1,2,2),3)
    print("Reverse control distinguishes one permitted key from two")
