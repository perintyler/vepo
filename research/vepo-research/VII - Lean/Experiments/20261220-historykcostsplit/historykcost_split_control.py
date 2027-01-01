"""Split repeated occurrences and merge back by an explicit assignment."""
from historykcost_profile_control import words,profile
from historyatomic_face_control import matches


def run(where,build=False):
    n=0
    for w in words(3,8):
        for k in range(len(set(w)),len(w)+1):
            u=list(w)
            back={x:x for x in w}
            while len(set(u))<k:
                j=next(i for i,x in enumerate(u) if u.count(x)>1)
                x=max(u)+1
                back[x]=u[j]
                u[j]=x
            assert len(set(u))==k and tuple(map(back.get,u))==w
            n+=1
    assert matches([0,1,2],[0,1]) and not matches([0,1],[0,1,2])
    assert profile([0,1,2])==(1,1,1) and matches([0,0,1,2],[0,1,2])
    print(n,"explicit lifts, strict width obstruction and uniform replacement")
