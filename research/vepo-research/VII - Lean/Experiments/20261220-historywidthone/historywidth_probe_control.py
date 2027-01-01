"""One query versus a list of short and rescaled targets."""
from itertools import combinations_with_replacement
from historyatomic_face_control import matches


def run(where,build=False):
    sources=[[0,1],[0,0,1],[1,4,1,2],[9,8,2,1],[1,1,2,2,2]]
    n=0
    for d in [2,3,4]:
        words=[list(w)*k for m in range(2,d+1) for w in combinations_with_replacement(range(d),m)
               if len(set(w))>=2 for k in [1,2,3]]
        sets=[{i for i,u in enumerate(sources) if matches(u,v)} for v in words]
        for mask in range(1<<len(sources)):
            q={i for i in range(len(sources)) if mask>>i&1}
            full=all(s&q for s in sets)
            assert full==any(len(set(sources[i]))>=d for i in q)
            n+=1
    assert matches([0,0,1],[0,0,1]) and not matches([0,0,1],[0,1,2])
    print(n,"policy decisions, removing the widest target can change the threshold")
