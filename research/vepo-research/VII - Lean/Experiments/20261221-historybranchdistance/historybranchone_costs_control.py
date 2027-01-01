"""Inspect distances of the appended node with and without shortcuts."""
from historybranchone_append_control import families,appended
from historybranches_structure_control import distances


def run(where,build=False):
    count=0
    for n,bits,g in families(8):
        if n:
            f=n+2
            assert distances(appended(n,g),f)=={f:0,0:2,1:1,2:1}
            count+=1
    print(count,"appended rows")
