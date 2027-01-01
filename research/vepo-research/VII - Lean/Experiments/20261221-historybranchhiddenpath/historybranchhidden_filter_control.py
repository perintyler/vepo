"""Every parent in a word containing its child is removed from the reduction."""
from historybranchhidden_view_control import choices,favors,append,view,product,branches


def run(where,build=False):
    count=0
    for n in range(1,4):
        for p in choices(n):
            if not favors(p):
                continue
            g=append(n,branches(n,[True]*n),p)
            f=n+2
            for w in product(range(n+3),repeat=4):
                top=view(g,[f,*w])[0]
                assert f in top and set(p).isdisjoint(top)
                count+=1
    print(count,"reductions with repeated inputs")
