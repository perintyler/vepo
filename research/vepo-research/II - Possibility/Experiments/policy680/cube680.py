from probe680 import *
from policy_cube import VisibleCube
cube=VisibleCube(ix,a.K)
print("private",len(cube.readers),len(cube.affected))
for rank in (0,1,cube.size-1):
    x=cube.select(rank)
    assert ix.matches(x)
    for i,m in enumerate(cube.masks):
        from repair_rules import labels,toggle
        assert cube.inverse(labels(toggle(x,m),cube.observations))==(rank,i)
