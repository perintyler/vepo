"""Changing bits toward the complement preserves both witnesses."""
def walk(n,s,t):
    for j in range(n):
        t=t&~(1<<j) | ((~s)&1<<j)
        yield t


def run(where,build=False):
    count=0
    for n in range(7):
        for s in range(1<<n):
            for t in range(1<<n):
                if not (s&~t and t&~s):
                    continue
                last=t
                for v in walk(n,s,t):
                    assert s&~v and v&~s and (v^last).bit_count()<=1
                    last=v
                assert last==((1<<n)-1)^s
                count+=1
    print(count,"incomparable walks")
