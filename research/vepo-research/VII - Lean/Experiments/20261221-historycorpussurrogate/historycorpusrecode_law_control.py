"""Compare label transfer in both directions through a surrogate."""
from historycorpusrecode_transfer_control import merges,product
from historycorpusrecode_demand_control import graph
from historycapacity_systems_control import profile,transfers


def run(where,build=False):
    fs=list(product(range(2),repeat=3))
    count=changed=0
    for t in product(product(range(3),[False,True]),repeat=3):
        ts=[t]
        systems={f:[profile(graph(ts,f,n)) for n in (2,3,4)] for f in fs}
        for f,r in product(fs,repeat=2):
            if not (merges(ts,f,r) and merges(ts,r,f)):
                continue
            a,b=systems[f],systems[r]
            for i,j in product(range(3),repeat=2):
                assert transfers(a[i],a[j])==transfers(b[i],b[j])
                count+=1
            if any((f[x]==f[y])!=(r[x]==r[y]) for (x,_),(y,_) in product(t,repeat=2)):
                changed+=1
    assert changed
    print(count,"comparisons,",changed,"recodings changing some acquired alias")
