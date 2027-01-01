"""Permute every free rank in an adversarial crossing, with no consecutive reserve."""
from itertools import permutations
from forkslots_controls import execute
from forkexit_family_control import parse,distances


def road(xs,hs,x,y,i):
    points=[x]+hs+[y]
    return [(a,i) for a in xs]+list(zip(points,points[1:]))


def run(where,build=False):
    ids=[1,4,7]
    free=[0,2,5,6]
    src=f"""#eval do
  IO.println (ForkSlots.fill {ids} 3 30 8)
  IO.println (ForkSlots.price {ids} 3 30 8)
"""
    cases=[]
    for seq in permutations(free):
        v=list(seq)
        src+=f"  IO.println (ForkSlots.road {ids} {v} 8 3 1 7)\n"
        cases.append(road(ids,v,1,7,3))
    lines=execute(where,src)
    assert parse(lines[0])==free and parse(lines[1])==8
    assert list(map(parse,lines[2:]))==cases
    for g in cases:
        assert distances(g,1)[7]==5
        assert all(not (set(distances(g,x))&set(free)) for x in [4,7])
    print("24 interleavings with T=B=8, including first internal rank zero")
