"""Check the simultaneous strict witness and failure of monotonicity in hit status."""
from historybranchhierarchy_repairs_control import expected,execute,literal_eval
from historybranchhierarchy_hierarchy_control import cases


def run(where,build=False):
    row=literal_eval(execute(where,"#eval results pairTrace")[0])
    assert row==[[3,5,6],[2,3,4,5,6],[0,2,3,4,5,6]]
    assert row==list(map(sorted,expected(3,{1,7},{1,7})))
    a={0,7,3,5,6}
    assert expected(3,{0},a)[1]=={1,2,4} and not expected(3,{0,7},a)[1]
    b={0,1,2}
    assert not expected(2,{0},b)[1] and expected(2,{0,1},b)[1]=={3}
    for n in range(4):
        count=sum(r<j<w for r,j,w in (expected(n,d,a) for d,a in cases(n)))
        assert (count>0)==(n==3)
        print(count,"simultaneous strict cases at width",n)
