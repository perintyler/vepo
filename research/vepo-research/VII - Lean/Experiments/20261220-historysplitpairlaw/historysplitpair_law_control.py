"""A strict gain first occurs at nine possible prices."""
from historysplitpair_tree_control import runs
from historysplitpair_search_control import possible
from historylosses_search_control import possible as common


def run(where,build=False):
    states={(c,w):k for c,w,i,j,k,a,qs in runs(where)}
    total=0
    for (c,w),k in states.items():
        n=c if w==1 else 2*c-1
        if n>10:
            continue
        assert possible(1,n,1,n,k)
        assert not k or not possible(1,n,1,n,k-1)
        assert common(1,n,1,n,0,0,k)==(n<=8 or n==10)
        total+=1
    assert states[5,2]==states[9,1]==3
    print(total,"budgets checked against independent common and separate cut games")
