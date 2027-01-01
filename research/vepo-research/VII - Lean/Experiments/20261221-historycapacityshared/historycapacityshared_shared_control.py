"""Every target key appears in at least one source row."""
from historycapacity_systems_control import product,transfers
from historycapacitypositive_law_control import restricted


def run(where,build=False):
    s=[{i for i in range(3) if (1<<i)&k} for k in range(8)]
    families=list(product(s,repeat=2))
    count=0
    for a,c in product(families,repeat=2):
        if not set.union(*c)<=set.union(*a):
            continue
        for m,b in product(range(6),range(4)):
            if m<2*b:
                assert restricted(a,c,m,b)==transfers(a,c)
                count+=1
    print(count,"shared-key comparisons")
