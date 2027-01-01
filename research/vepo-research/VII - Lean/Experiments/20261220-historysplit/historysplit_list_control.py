"""Enumerate the Lean test lists and compare against distinct fractions."""
from ast import literal_eval
from fractions import Fraction
from historysplit_controls import execute


def ratios(d):
    if d==2:
        return {Fraction(1,2)}
    return {Fraction(i,n) for n in range(3,d+1) for i in range(1,(n+1)//2)}


def run(where,build=False):
    lines=execute(where,"#eval do\n  for d in List.range 13 do IO.println (tests d)")
    assert len(lines)==13
    for d,line in enumerate(lines):
        words=literal_eval(line)
        xs={Fraction(w.count(0),len(w)) for w in words}
        assert len(xs)==len(words) and xs==ratios(d)
        assert all(len(w)<=d and w==[0]*r.numerator+[1]*(r.denominator-r.numerator)
                   for w in words for r in [Fraction(w.count(0),len(w))])
    print("all lists through 12 match independently reduced ratios")
