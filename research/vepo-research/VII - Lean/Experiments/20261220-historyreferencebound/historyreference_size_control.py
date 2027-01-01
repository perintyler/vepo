"""Locate the largest schedule and test the last shortcut family."""
from historyreference_choice_control import certs,family


def run(where,build=False):
    for n in range(7):
        ids=list(range(n))
        sizes=list(map(len,certs(where,ids,list(family(ids)))))
        assert max(sizes)==(max(0,n-2) if n<4 else (n-1)**2//4+1)
        print(n,len(sizes),min(sizes),max(sizes))
    for n in range(4,21):
        ids=[(i*19+3)%97 for i in range(n)]
        g=list(zip(ids,ids[1:]))
        plans=certs(where,ids,[g,g+[(ids[-3],ids[-1])]])
        assert list(map(len,plans))==[(n-1)**2//4+i for i in [0,1]]
    print("attainment family checked through twenty sites")
