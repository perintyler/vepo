"""All paths outside root keep the same optimum distance."""
from historybranchbias_lists_control import families,choices,append,distances


def run(where,build=False):
    count=0
    for n,bits,g in families(4):
        base=[e for e in g if e[1]!=1 or e[0]==0]
        for p in choices(n):
            for x in range(n+3):
                a,b=[distances(append(n,h,p),x) for h in (g,base)]
                assert set(a)==set(b)
                a.pop(1,None)
                b.pop(1,None)
                assert a==b
                count+=1
    print(count,"nonroot distance comparisons")
