from source import paths
from canopy import forest,size
from math import prod
def estimate(t):
    return 1+prod(estimate(x) for x in t) if t else 1
def show(t):
    return (size(t),estimate(t),len(t),sum(bool(x) for x in t))
for t in forest(paths):
    if size(t)>1:print(show(t),list(map(show,[x for x in t if x])))
