"""Compare a prefix of the two infinite families via singleton tests."""
from historyfinite_controls import execute
from historyatomic_face_control import matches
from ast import literal_eval


def run(where,build=False):
    skew=literal_eval(" ".join(execute(where,"#eval (List.range 12).map skew")))
    scaled=[[0,1]*k for k in range(2,14)]
    assert all(matches(u,v) for u in scaled for v in scaled)
    for i,u in enumerate(skew):
        for j,v in enumerate(skew):
            assert matches(u,v)==(j==0 or j==i)
    for k in range(1,len(skew)):
        assert all(any(matches(u,v) for u in skew[:k]) for v in skew[:k])
        assert not any(matches(u,skew[k]) for u in skew[:k])
    print("12 scaled profiles agree. Every proper nonempty skew prefix misses the next word.")
