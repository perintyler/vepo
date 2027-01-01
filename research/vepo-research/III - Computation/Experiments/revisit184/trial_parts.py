import random,math
from collections import Counter
from root import run,C
from bar import curve
E=[(0,1),(2,3),(0,4),(2,4),(0,5),(2,5)]
W=[4,4,4,4,2,3]
D=[4,4,0,0,0,0]
# Costs excluding invariant dead charges
seen={i:curve(E,W,D,i) for i in range(64)}
assert max(len(v[2]) for v in seen.values())==1

