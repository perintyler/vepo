"""Compare Lean-generated batches with direct scores on every subgraph."""
from ast import literal_eval
from itertools import product
from suite_controls import execute
from suite_probe_control import passes, answer
from walk_choice_control import bundle


def subsets(g):
    return [[e for e,t in zip(g,mask) if t] for mask in product((0,1),repeat=len(g))]


def emit(hi,ids):
    return (f"#eval IO.println (suite {ids} (readBook {bundle(hi,ids)}) |>.map "
            f"(fun r => (r.word,r.label,r.limit)))\n")


def run(where,build=False):
    shortcut=[(2,0),(2,1),(1,0)]
    refs=[(g,[0,2]) for g in subsets(shortcut)]+[
          ([(2,0),(3,0),(4,0)],[2,3,4]), ([(2,0),(0,2)],[0,2,2])]
    out=execute(where,"".join(emit(g,ids) for g,ids in refs))
    checks=tests=0
    for (hi,ids),line in zip(refs,out,strict=True):
        suite=[(w,c,n) for w,(c,n) in literal_eval(line)]
        print(hi,ids,suite)
        labels=[c for w,c,n in suite]
        assert len(set(labels))==len(labels)
        tests+=len(labels)
        words=[w for k in range(2,5) for w in product(set(ids),repeat=k)]
        events=[(w,answer(hi,w)) for w in words]
        for w,c,n in suite:
            assert answer(hi,w)==(n,c)
            assert set(w)=={x for v,z in events if z and z[1]==c for x in v}
        for lo in subsets(hi):
            assert all(passes(lo,r) for r in suite)==all(answer(lo,w)==z for w,z in events)
            checks+=1
        if hi==shortcut:
            left,right=hi[1:],[]
            assert answer(left,ids)==(2,0) and answer(right,ids) is None
            assert all(passes(left,r)==passes(right,r) for r in suite)
    print(tests,"reference tests,",checks,"subgraphs, non-separating control")
