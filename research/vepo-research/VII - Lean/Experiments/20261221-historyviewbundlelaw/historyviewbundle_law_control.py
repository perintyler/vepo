"""Compare the short test to all subsets and challenge a smaller cutoff."""
from historyviewbundle_fixed_control import decisions,subsets,product


def run(where,build=False):
    ls=subsets(4)
    caps=[[i,b,*w] for i,b,w in product(range(5),[1,3,4],[[1]*4,[0,1,2,3]])]
    rows=decisions(where,[list(range(4))],caps,ls)
    probes=[rows[i:i+16] for i in range(0,len(rows),16)]
    failures=set()
    for i,j in product(range(len(caps)),repeat=2):
        bad=[len(l) for l,x,y in zip(ls,probes[i],probes[j]) if x and not y]
        limit=min(caps[i][0],caps[j][0]+1)
        if bad:
            assert min(bad)<=limit
            if min(bad)==limit:
                failures.add(limit)
    assert failures=={1,2,3,4}
    print(len(caps)**2,"capacity pairs, tight examples for bounds",sorted(failures))
