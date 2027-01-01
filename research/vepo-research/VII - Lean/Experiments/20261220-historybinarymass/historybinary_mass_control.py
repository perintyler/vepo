"""Check exact-size proportional representatives using evaluated Lean words."""
from ast import literal_eval
from collections import Counter
from itertools import combinations_with_replacement
from historybinary_controls import execute


def run(where,build=False):
    cases=[(w,d) for n in range(1,6) for w in combinations_with_replacement([0,4,19],n)
           for d in range(9)]
    src="#eval do\n"+"".join(f"  IO.println (represent {list(w)} {d})\n" for w,d in cases)
    ok=0
    for (w,d),line in zip(cases,execute(where,src),strict=True):
        v=literal_eval(line)
        valid=all((n*d)%len(w)==0 for n in Counter(w).values())
        assert (len(v)==d)==valid
        if valid:
            assert all(v.count(i)*len(w)==w.count(i)*d for i in set(w)|set(v))
            ok+=1
    assert not any(c*0 for c in [2,7,11])
    print(len(cases),"size checks,",ok,"valid including zero, positivity required separately")
