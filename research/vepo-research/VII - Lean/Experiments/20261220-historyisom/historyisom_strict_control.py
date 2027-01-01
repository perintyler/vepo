"""At equal support check all strict orientations."""
from itertools import combinations_with_replacement
from historyatomic_face_control import matches
from historyinterface_cap_control import profile

words=[w for n in range(2,7) for w in combinations_with_replacement(range(3),n) if len(set(w))>=2]


def run(where,build=False):
    seen=strict=0
    for u in words:
        for v in words:
            if len(set(u))!=len(set(v)):
                continue
            p,q=profile(u),profile(v)
            assert matches(u,v)==(p==q or max(q)==1)
            assert (matches(u,v) and not matches(v,u))==(max(p)>1 and max(q)==1)
            strict+=int(max(p)>1 and max(q)==1)
            seen+=1
    print(seen,"equal widths,",strict,"strict")
