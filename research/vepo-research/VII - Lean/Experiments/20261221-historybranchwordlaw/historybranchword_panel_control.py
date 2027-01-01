"""Compare all group signatures and falsify the wrong bit convention."""
from historybranchword_word_control import model,sites,view,signature


def run(where,build=False):
    count=wrong=0
    for n in range(1,7):
        for s in range(2**n):
            groups=range(2**n)
            def observed(k):
                h=model(n,k)
                return tuple(g==0 or view(h,sites(n,g))[2]==1 for g in groups)
            target=signature(s,groups)
            assert observed(s)==target
            wrong+=observed(s^(2**n-1))!=target
            count+=1
    assert wrong==count
    print(count,"profiles, all changed with reversed bit interpretation")
