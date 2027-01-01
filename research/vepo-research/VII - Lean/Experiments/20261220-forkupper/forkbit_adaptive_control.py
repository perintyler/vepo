"""Adaptive retrieval and fixed separation of generated panel coordinates."""
from itertools import combinations
from forkbit_controls import execute
from panel_count_control import pre, read
from suite_batch_control import subsets


def run(where,build=False):
    gs=subsets([(1,0),(2,0),(2,1)])
    src="open Envelope.Panel\n"+pre
    for pop in [gs,gs[::-1],gs+gs,[[],[]]]:
        src+=f"#eval IO.println (panelText [1,2] {pop})\n"
    out=execute(where,src)
    assert len(out)==4
    trials=fixed=0
    for msg in out:
        n,keys=read(msg)
        classes=set(map(tuple,keys))
        for e in range(4):
            for key in classes:
                for lost in combinations(range(n+e),e):
                    trials+=1
                    seen=[]
                    for k in range(n+e):
                        if k not in lost:
                            seen.append(key[len(seen)])
                    assert tuple(seen)==key
            for lost in combinations(range(n*(e+1)),min(e,n*(e+1))):
                fixed+=1
                def obs(key):
                    return tuple(key[k//(e+1)] for k in range(n*(e+1)) if k not in lost)
                assert len(set(map(obs,classes)))==len(classes)
        if len(classes)>1:
            assert len({tuple(None for _ in key) for key in classes})==1
    print(trials,"adaptive recoveries,",fixed,"fixed mask partitions, all-missing collision")
