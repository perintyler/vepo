"""Exercise the conjunction used in directed policy comparisons."""
from historybranchcorpus_bits_control import table,model
from historycorpusrecode_demand_control import graph
from historycapacity_systems_control import profile,transfers


def run(where,build=False):
    t=[(1,False),(3,False),(2,False),(1,True),(3,True)]
    def test(f):
        rows=[profile(graph([t],f,k)) for k in [2,4,6,8]]
        return [transfers(x,y) for x in rows for y in rows]
    baseline=test(range(4))
    pairs,rows=table(2,list(range(6)),[model(2,s) for s in range(4)])
    masks={frozenset(pairs)}
    for _,eq,_ in rows:
        masks|={a&eq for a in masks}
    count=0
    for p in masks:
        full=all(not {1,3}.intersection(e) for e in p)
        seen=all(not {1,3}.intersection(e) or 0 in e for e in p)
        assert full==seen
        if full:
            labels=[min([x]+[a for a,b in p if b==x]) for x in range(4)]
            assert test(labels)==baseline
            count+=1
    assert count
    print(len(masks),"partitions,",count,"faithful label checks")
