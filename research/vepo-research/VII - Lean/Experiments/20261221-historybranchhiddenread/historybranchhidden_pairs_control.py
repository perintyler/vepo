"""Compare exact reduced partitions on all subsets and on witness pairs."""
from historybranchhidden_view_control import choices,favors,append,view,product,branches
from historybranchreduced_law_control import subsets


def run(where,build=False):
    count=0
    for n in range(1,5):
        f=n+2
        words=subsets(range(n+3))
        for p in choices(n):
            forward,back={},{}
            for s in product([False,True],repeat=n):
                g=append(n,branches(n,s),p)
                want=tuple(s[i-2] for i in range(2,n+2) if i not in p and favors(p))
                pair=tuple(view(g,[i,f])[2] for i in range(2,n+2) if i not in p and favors(p))
                assert pair==want
                sig=tuple(view(g,w)[2] for w in words)
                assert forward.setdefault(want,sig)==sig and back.setdefault(sig,want)==want
                count+=1
    print(count,"matching reduced partitions")
