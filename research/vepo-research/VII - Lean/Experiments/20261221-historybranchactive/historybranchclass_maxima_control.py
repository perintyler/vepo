"""Compare the surviving sites and their order to an independent list filter."""
from historybranchclass_quiet_control import model,view,words


def run(where,build=False):
    count=0
    for n in range(4):
        gs=[model(n,s) for s in range(2**n)]
        for w in words(n,4):
            if n+3 not in w:
                continue
            expected=[x for x in dict.fromkeys(w) if 2<=x<n+2 or x==n+3]
            for h in gs:
                top,_,red=view(h,w)
                assert top==expected and (red is None)==(len(top)==1)
            count+=1
    print(count,"ordered reductions with tip")
