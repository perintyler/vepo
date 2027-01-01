"""Try all one-vertex menus together, then the two prescribed choices."""
from historybranchtrials_arm_control import branches,product,choices,append,view


def run(where,build=False):
    for n in range(1,6):
        def count(ps):
            return len({tuple(view(append(n,branches(n,s),p),[i,n+2])[2]
                        for i in range(2,n+2) for p in ps)
                        for s in product([False,True],repeat=n)})
        assert count(choices(n))==(2**n if n>=2 else 1)
        if n>=2:
            assert count([[2,1],[3,1]])==2**n
            assert count([[2,1],[2,1]])==2**(n-1)
    print("one leaf obstruction and two distinct choices through five leaves")
