"""Adding outside before dropping always has a shared positive."""
def run(where,build=False):
    count=0
    for n in range(7):
        for s in range(1<<n):
            for t in range(1<<n):
                if s&~t and t&~s:
                    d=(s&~t)&-(s&~t)
                    g=(t&~s)&-(t&~s)
                    x=s|g
                    y=x^d
                    assert s&x and (s^x).bit_count()==(x^y).bit_count()==1
                    assert s&~y and y&~s
                    count+=1
    assert 1&(1^1)==0
    print(count,"two-step starts")
