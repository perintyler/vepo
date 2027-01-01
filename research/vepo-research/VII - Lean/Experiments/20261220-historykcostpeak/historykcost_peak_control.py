"""Compute the maximal classes by pairwise matching and delete each candidate."""
from historykcost_profile_control import words,profile,realize,required
from historyatomic_face_control import matches


def run(where,build=False):
    checks=deletions=0
    for k in range(2,5):
        for d in range(2,7):
            ps={profile(w) for w in words(k,d)}
            table={p:{q for q in ps if matches(realize(p),realize(q))} for p in ps}
            peaks={p for p in ps if all(q in table[p] for q in ps if p in table[q])}
            assert peaks==required(k,d)
            assert set().union(*(table[p] for p in peaks))==ps
            for p in peaks:
                assert p not in set().union(*(table[q] for q in peaks-{p}))
                deletions+=1
            checks+=len(ps)**2
    print(checks,"ordered matches and",deletions,"essential deletions")
