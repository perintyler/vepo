from pilot import trees
from canopy import profile, size,_options,_blocks
from pooled import project,join
def strip(t):
    return tuple(sorted(strip(x) for x in t[1]))
def describe(t):
    return '('+''.join(describe(x) for x in t)+')'
examples={}
for n in range(1,11):
    for t in trees(n):
        tree=strip(t)
        p=profile(tree,3)
        examples.setdefault(p,tree)
    print(n,len(examples),_options.cache_info().currsize,_blocks.cache_info().currsize,flush=True)
    assert _options.cache_info().currsize+_blocks.cache_info().currsize<1000000
tries=0
best=None
for a,x in examples.items():
    for b,y in examples.items():
        if a>=b or project(a)!=project(b):continue
        for c,z in examples.items():
            tries+=1
            assert tries<2000000
            if project(join(a,c))==project(join(b,c)):continue
            score=(size(x)+size(y)+size(z),size(z),size(x))
            if best is None or best>score:
                best=score
                print('difference',best,describe(x),describe(y),describe(z),a,b,c,project(join(a,c)),project(join(b,c)))
print('tries',tries)
