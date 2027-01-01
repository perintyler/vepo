"""At the penultimate length the expensive winner still loses both ties."""
from historyunknown_raw_control import tables,answer


def run(where,build=False):
    tests=[]
    for c in range(1,13):
        left=[0]+list(range(3,3+c-1))+[2]
        right=[1]+list(range(40,40+c-1))+[2]
        g=list(zip(left,left[1:]))+list(zip(right,right[1:]))
        assert answer(g,[0,1])==(2*c,2)
        tests.append((g,[0,1]))
    for i,(g,c,out) in enumerate(tables(where,tests),1):
        assert i==c
        for (x,y),row in out.items():
            assert row[1:]==[x]*(2*c+1)+[2]
    print(2*len(tests),"oriented last-length witnesses")
