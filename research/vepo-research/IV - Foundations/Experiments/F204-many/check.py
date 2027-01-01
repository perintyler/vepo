from itertools import permutations
ops=0
def step():
    global ops
    assert ops<850000
    ops+=1
def val(n,a,d):
    m=n-a
    b=m//2
    assert n-a-d>=b
    return a*(n-d)+d*d+b*m+(m-b)**2
for n in range(1,10):
    a=n//2
    d=n//4
    b=(n-a)//2
    hi=0
    for p in permutations(range(n)):
        step()
        rows=set(range(n))
        cols=set(range(n))
        first=set(range(a))
        left=set(range(n-d))
        seen=set()
        def wave(rectangles):
            S={(i,j) for A,B in rectangles for i in A for j in B}
            assert not S&seen
            seen.update(S)
            for i in list(rows):
                if (i,p[i]) in S:
                    rows.remove(i)
                    cols.remove(p[i])
        wave([(first,left)])
        chosen=set(sorted(cols&left)[:b])
        assert len(chosen)==b
        wave([(rows&first,cols-left),(rows-first,chosen)])
        assert not rows&first and not cols&chosen and len(rows)==n-a-b
        wave([(rows,cols)])
        assert not rows
        hi=max(hi,len(seen))
    assert hi==val(n,a,d)
    print(n,hi,8*hi-5*n*n,ops)
for n in range(1,121):
    a=n//2
    d=n//4
    bound=val(n,a,d)
    assert 0<=8*bound-5*n*n<=8
    for x in range(n+1):
        for y in range(min(x,(n-x+1)//2)+1):
            step()
            assert val(n,x,y)>=bound,(n,x,y,bound,val(n,x,y))
print(ops)
