"""Test collisions before and after changing the number of labels."""
from itertools import product
from historyatomic_face_control import ratio


def run(where,build=False):
    checked=0
    for k in range(2,6):
        source=list(range(k))+[0,1,0]
        target=[x+4 for x in source]*2
        for f in product(range(4,k+4),repeat=k):
            image=[f[x] for x in source]
            if ratio(image,target):
                assert len(set(f))==k
                checked+=1
    assert ratio([0,0,1],[0,1,0]) and len(set([0,0,1]))<3
    print(checked,"surjective equal-width assignments on mixed examples, lower width allows merging")
