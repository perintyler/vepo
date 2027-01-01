"""Coprime split projections and falsifying controls at six."""
from math import gcd
from ast import literal_eval
from historysharp_controls import execute


def run(where,build=False):
    src="""#eval do
  for n in List.range 101 do
    let w := if n%2=1 then split n else blocks n (part n)
    IO.println [w.length,w.count 0,w.count 1]"""
    rows=execute(where,src)
    nchecks=0
    for n,line in enumerate(rows):
        if n<5:
            continue
        size,a,b=literal_eval(line)
        assert n==size==a+b
        options=[i for i in range(2,n-1) if gcd(i,n)==1]
        if n==6:
            assert not options and min(a,b)<2
            assert 2*3==1*6
            continue
        assert a in options and b in options
        for length in range(1,3*n+1):
            q,r=divmod(length*a,n)
            assert (not r)==(length%n==0)
            if not r:
                assert q>=2 and length-q>=2
            nchecks+=1
    print(nchecks,"projected lengths, no dense coprime split at six")
