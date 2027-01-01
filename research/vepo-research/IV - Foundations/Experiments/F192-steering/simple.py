from itertools import product
steps=0
def run(a,b,c,d,A,B,C,D,m):
    x,w,y,v=(B,A,C,D) if m==0 else (C,D,B,A)
    if v:
        if y: second,hint,cost=1,None,2
        else:
            if x:return None
            second,hint,cost=0,m,3
    else:
        if not x:second,hint,cost=0,None,2
        else:second,hint,cost=w,1-m,3
    if hint is None:
        return a*b or c*d,second,6
    if hint==0:
        if b:return None
        return c*d,second,6
    if not a:return c*d,second,6
    if not b:return None
    return 1,second,5
for z in product(range(2),repeat=8):
    a,b,c,d,A,B,C,D=z
    for m in (0,1):
        steps+=1
        result=run(*z,m)
        if m==(B if not b else 1-C):assert result
        if result:assert result[:2]==(a*b or c*d,A*B or C*D) and result[2]<=6
print('cases',steps)
