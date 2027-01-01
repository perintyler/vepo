"""A private detour out of the first old branch with a common hidden sink."""
from historylong_distance_control import schedules
from walk_local_control import distances


def fork(k):
    assert 3<=k<40
    left=[0,*range(3,k+2),2]
    right=[1,*range(50,50+k-1),2]
    edges=list(zip(left,left[1:]))+list(zip(right,right[1:]))+[(3,49),(49,4)]
    return edges,[e for e in edges if e!=(3,4)]


def run(where,build=False):
    count=0
    for d in range(4):
        k=max(3,d+1)
        h,g=fork(k)
        for fresh,edges in schedules(d):
            for x in fresh+[0,1]:
                a,b=distances(h+edges,x),distances(g+edges,x)
                assert set(a)==set(b)
                for i in fresh+[0,1]:
                    assert a.get(i)==b.get(i)
                    if i in a:
                        assert a[i]<=d
                if 2 in a:
                    assert d<a[2]<=b[2]
                count+=1
    print(count,"source rows, stable reach, cheap rivals and costly shared sink")
