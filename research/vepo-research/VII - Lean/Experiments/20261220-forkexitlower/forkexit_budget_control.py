"""Exhaust small subwords with multiplicities on the printed extension."""
from itertools import combinations_with_replacement
from forkexit_family_control import family,observe


def run(where,build=False):
    w,cases=family(where,[2,3,4],5,1,3)
    n=passes=0
    for length in range(2,7):
        for word in combinations_with_replacement(w,length):
            expected=observe(cases[0][0],word)
            success=all(observe(es,word)!=expected for es,_ in cases[1:])
            assert success==(list(word)==w)
            passes+=success
            n+=1
    assert passes==1
    print(n,"multisets of size 2 to 6 with only the full set separating")
    # Duplicating a tip many times cannot yield six distinct tips.
    for skip in w:
        word=[x for x in w if x!=skip]*4
        assert any(observe(es,word)==observe(cases[0][0],word) for es,_ in cases[1:])
