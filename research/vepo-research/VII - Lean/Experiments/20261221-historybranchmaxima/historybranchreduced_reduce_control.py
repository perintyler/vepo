"""Test ordered maximal-site reduction in both orientations."""
from historybranchreduced_extension_control import families,extend
from historyboth_entry_control import view


def run(where,build=False):
    count=0
    for n,bits,g in families(7):
        for i,b in enumerate(bits,2):
            for w in ([i,n+3],[n+3,i]):
                assert view(extend(n,g),w)==(w,int(b),int(b))
                count+=1
    print(count,"ordered comparisons")
