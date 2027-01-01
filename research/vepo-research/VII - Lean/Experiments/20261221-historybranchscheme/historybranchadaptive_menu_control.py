"""The fixed ordered menu meets the formula and loses recognition on any deletion."""
from historybranchadaptive_tree_control import menus
from historybranchpool_flip_control import local


def run(where,build=False):
    count=removed=0
    for n,s,gs in menus(where,8):
        want=[1<<i for i in range(n) if s>>i&1]
        if s!=2**n-1:
            want.append((2**n-1)^s)
        assert sorted(gs)==sorted(want) and local(n,s,gs)
        for j in range(len(gs)):
            assert not local(n,s,gs[:j]+gs[j+1:])
            removed+=1
        count+=1
    print(count,"Lean menus,",removed,"essential groups")
