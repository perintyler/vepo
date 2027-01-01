"""Check low-width exceptions and identify every extremizer through width three."""
from historybranchsavings_extra_control import cases,saved


def extreme(n,d,a):
    return d=={0,(1<<n)-1} and not any(x.bit_count()==1 for x in a)


def run(where,build=False):
    for n in range(4):
        hist=[0]*(n+1)
        for d,a in cases(n):
            delta=len(saved(n,d,a))
            assert delta<=n
            if n>=3:
                assert (delta==n)==extreme(n,d,a)
            hist[delta]+=1
        assert max(i for i,c in enumerate(hist) if c)==[0,0,1,3][n]
        print(n,hist)
