"""Exhaust families including mixed widths and empty projections."""
from functools import cache
from historyinterface_cap_control import project,profile
from historykcost_profile_control import realize
from historyatomic_face_control import matches


@cache
def covers(p,q):
    return matches(realize(p),realize(q))


def main(ps,k):
    top={p for p in ps if len(p)==k}
    return {p for p in top if p[0]!=p[-1]} or top


def run(where,build=False):
    words=[[0],[0,1],[0,0,1],[0,0,0,1],[0,1,2],[0,0,1,2],[0,1,2,3],[0,0,1,2,3]]
    n=0
    for k in range(5):
        ps=[project([w],k) for w in words]
        for mask in range(1<<len(words)):
            ids=[i for i in range(len(words)) if mask>>i&1]
            full=set().union(*(ps[i] for i in ids))
            top=main(full,k)
            small={profile(words[i]) for i in ids if 2<=len(set(words[i]))<k}
            assert top|small<=full
            assert all(any(covers(p,q) for p in top|small) for q in full)
            assert all(not any(covers(p,q) for p in full-{q}) for q in top)
            n+=1
    mixed=project([[0,1,2],[0,0,0,1]],3)
    assert not any(covers(p,(1,3)) for p in main(mixed,3))
    print(n,"policies and caps, dropping a narrow original can fail")
