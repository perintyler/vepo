"""Changing the owner of the deleted hidden edge preserves the policy test."""
from historydag_cut_control import emit,answer
from historyatomic_face_control import faces,images,matches


patterns=[[0,1],[0,0,1],[0,0,0,1],[0,0,1,2],[1,0,2],[1,2,0,1,2,2,2]]


def separates(g,h,ids,u):
    return any(answer(g,t)!=answer(h,t) for r in faces(u) for t in images(r,ids))


def run(where,build=False):
    cases=[(w,a) for w in patterns for a in sorted(set(w))]
    count=0
    for (w,_),(hi,lo,*_) in zip(cases,emit(where,cases),strict=True):
        for u in patterns:
            ok=separates(hi,lo,sorted(set(w)),u)
            assert ok==matches(u,w)
            count+=ok
    print(len(cases)*len(patterns),"single-deletion tests",count,"detections")
