"""Check tagged reuse limitations on a small finite interval."""
from itertools import product


def response(bits,tags):
    return tuple(v if t=="ok" else t for v,t in zip(bits,tags,strict=True))


def run(where,build=False):
    tags=list(product(("ok","error","busy"),repeat=3))
    checks=0
    for bits in product(range(2),repeat=3):
        for u,v in product(tags,repeat=2):
            assert (response(bits,u)==response(bits,v))==(u==v)
            checks+=1
    bits=(1,0,1)
    # Empty and full optional sets are ready, exactly one optional edge triggers a refusal.
    worlds=list(product((0,1),repeat=2))
    schedule={w:("ok","busy" if sum(w)==1 else "ok","ok") for w in worlds}
    answers=[response(bits,schedule[w]) for w in worlds]
    assert answers[0]==answers[-1]!=answers[1]
    assert response(bits,tags[-1])==response((0,0,0),tags[-1])
    resident=set()
    mapped=set()
    for w,hit in [(worlds[0],False),(None,False),(worlds[0],True),(worlds[1],False),(worlds[1],True)]:
        if w is None:
            assert not hit
            continue
        key=schedule[w]
        assert not hit or (w in resident and key in mapped)
        assert answers[worlds.index(w)]==response(bits,key)
        resident,mapped={w},{key}
    print(checks,"schedule comparisons, intermediate refusal and total masking detected")
