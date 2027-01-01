"""Test the strict gap with fixed overhead, including longer lists."""
from historybranchjoint_one_control import bags,bits


def gap(n,i,w):
    d=w.count(n+3)-w.count(0)-w.count(n+2)
    return (1 not in w and 0<w.count(i+2)<d
            and all(w.count(j+2)>=d for j in range(n) if i!=j))


def run(where,build=False):
    count=0
    for n in [2,3]:
        for w in bags(n,2*n+3):
            row=[bits(n,s,w) for s in range(2**n)]
            for i in range(n):
                assert (row.count(row[1<<i])==1)==gap(n,i,w)
                count+=1
    print(count,"gap comparisons")
