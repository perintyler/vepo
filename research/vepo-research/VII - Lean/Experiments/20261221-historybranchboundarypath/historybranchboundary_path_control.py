"""Check the connected path through the complement."""
from historybranchdiagnosis_walk_control import walk


def run(where,build=False):
    count=0
    for n in range(6):
        for s in range(1<<n):
            cross={t for t in range(1<<n) if s&~t and t&~s}
            for u in cross:
                for t in cross:
                    path=[u,*walk(n,s,u)]+list(reversed([t,*walk(n,s,t)]))
                    assert path[0]==u and path[-1]==t and set(path)<=cross
                    assert all((a^b).bit_count()<=1 for a,b in zip(path,path[1:]))
                    count+=1
    print(count,"incomparable paths")
