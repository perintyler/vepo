"""The three-score obstruction, contrasted with a two-score branch."""
from historylosses_search_control import possible


def run(where,build=False):
    n=0
    for e in range(5):
        for d in range(5):
            assert not possible(1,3,1,3,e,d,e+d+1)
            assert possible(1,3,1,3,e,d,e+d+2)
            assert possible(1,2,1,2,e,d,max(e,d)+1)
            assert not possible(1,2,1,2,e,d,max(e,d))
            n+=1
    print(n,"two- and three-score boundaries")
