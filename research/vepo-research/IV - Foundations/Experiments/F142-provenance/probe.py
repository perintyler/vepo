from fractions import Fraction as F
from provenance import Trial,plan,certify
for inputs in [('ab','bc','ca'),('a','b','c'),('a','a','a'),('abc','ade','bdf','cef')]:
    jobs=tuple(Trial(str(i)*64,"a.py",tuple(s)) for i,s in enumerate(inputs))
    for b in (2,3):
        print(inputs,b,plan(jobs,b,F(1,2)))
