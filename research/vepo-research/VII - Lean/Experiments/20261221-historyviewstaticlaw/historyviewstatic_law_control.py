"""Compare adaptive source and destination families independently with static keys."""
from historyviewstatic_route_control import static
from historyviewfocus_coverage_control import check,queries,ident,adequate,subsets,product,valid


def compare(first,second):
    source,target=check(first)[0],check(second)[0]
    left,right=static(first),static(second)
    for limited,m in product([False,True],range(16)):
        for xs in subsets(4):
            def test(a,b):
                return all(adequate(xs,f,g,m) for f,g in product(valid(a,limited,m),valid(b,limited,m)))
            assert test(source,target)==test(left,right)
    print(len(source),len(target),"to",len(left),len(right),"512 decisions")


def run(where,build=False):
    compare([ident],queries(True))
    compare([ident,(0,1,1,1)],queries(False))
    compare(queries(False),queries(True))
    assert not adequate([1,3],(0,0,0,0),(0,1,1,1),2)
