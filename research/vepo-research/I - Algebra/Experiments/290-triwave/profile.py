from source import paths
from cushion import compile_forest
from twowave import policies
def tips(x):
    if not x.children:yield x.path
    for y in x.children:yield from tips(y)
def profile(x,d=0):
    if not x.children:return
    k=policies([b'/'.join(p.split(b'/')[d:]) for p in tips(x)])[0].worst
    if d==0 or k>x.worst or x.rule in ('share','mixed'):
        print(' '*d,x.path.decode(),x.rule,x.worst,k)
    for y in x.children:profile(y,d+1)
for x in compile_forest(paths):profile(x)
