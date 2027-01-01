"""The new tip has no path to any leaf."""
from historybranchreduced_extension_control import families,distances,extend


def run(where,build=False):
    count=0
    for n,bits,g in families(8):
        h=extend(n,g)
        assert distances(h,n+3)=={n+3:0,n+2:1,1:1,0:2}
        assert all(n+3 not in distances(h,i) for i in range(2,n+2))
        count+=1
    print(count,"incomparable tip and leaf families")
