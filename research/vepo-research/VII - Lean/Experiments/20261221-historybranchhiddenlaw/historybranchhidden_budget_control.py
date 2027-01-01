"""One common vertex loses information even when each individual bit is readable."""
from historybranchhidden_view_control import append,view,product,branches
from historybranchreduced_extension_control import extend


def run(where,build=False):
    count=0
    for n in range(1,9):
        rows=set()
        for s in product([False,True],repeat=n):
            g=branches(n,s)
            two=extend(n,g)
            got=tuple(view(two,[i+2,n+3])[2] for i in range(n))
            assert got==s
            rows.add(got)
            if n>=2:
                for i in range(n):
                    alt=append(n,g,[1,2+((i+1)%n)])
                    assert view(alt,[i+2,n+2])[2]==s[i]
                    count+=1
        assert len(rows)==2**n
    print(count,"per-coordinate one-site choices plus two-site common readout")
