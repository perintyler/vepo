"""When the tip does not occur, all three observations are constant."""
from historybranchclass_quiet_control import model,view,words


def run(where,build=False):
    count=0
    for n in range(4):
        gs=[model(n,s) for s in range(2**n)]
        for w in words(n,4):
            if n+3 in w:
                continue
            ref=view(gs[0],w)
            assert all(view(h,w)==ref for h in gs[1:])
            count+=1
    assert view(model(1,0),[2,4])!=view(model(1,1),[2,4])
    print(count,"tip-free words, with a contrasting active pair")
