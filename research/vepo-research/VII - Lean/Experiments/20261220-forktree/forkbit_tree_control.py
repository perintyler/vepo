"""Check adaptive retry depth on singleton exception outcomes by finite recursion."""
from functools import cache
from forkbit_controls import execute


@cache
def possible(xs,e,k):
    if len(xs)<2:
        return True
    if not k or (e and not possible(xs,e-1,k-1)):
        return False
    for c in xs:
        if all(possible(tuple(i for i in xs if (i==c)==b),e,k-1) for b in [0,1]):
            return True
    return False


def run(where,build=False):
    for n in range(7):
        xs=(0,*range(2,n+2))
        for e in range(4):
            for k in range(11):
                assert possible(xs,e,k)==(not n or n+e<=k)
    src="""#eval do
  for i in labels 6 do
    let x := choose (book (base i) ports) ports
    IO.println ((x.map Prod.fst).getD 0)
"""
    out=execute(where,src)
    assert list(map(int,out))==[0,2,3,4,5,6,7]
    assert not possible((0,2,3),0,1)
    print("308 adaptive budgets, full IDs",out,"recursion",possible.cache_info())
