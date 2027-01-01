from ramp237 import *
from atomic_groups import Groups

def zigzag(d):
    s=[1]*d
    w=2*d+1
    M=4*w*d
    A=[[0]*d for _ in range(3)]
    rules=[]
    for i in range(d):
        for t in range(3):
            sign=1 if i%2==0 else -1
            A[t][i]=M*sign if (t-i)%3==2 else 1-sign*w
        if i:
            lo,hi=(i-1,i)if i%2 else (i,i-1)
            rules.append((-hi-1,lo+1))
            A[i%3][lo]-=M
            A[i%3][hi]+=M
    return Groups(list(range(d)),rules),s,A,w

def test(d,n):
    g,s,A,k=zigzag(d)
    f=Flow()
    v,p=cut(g,s,A*n,k,f)
    u,P,a,b=quotient(g,s,A,k,n,f)
    assert evaluate(s,A*n,k,p)==v and u<v
    for i in range(d):
        assert not (p[i]|p[i+1])>>i&1
        for t in [i+3,i+4]:
            assert p[t]>>i&1
    print('test',d,n,k,v,u,v-u,f.arc_visits)
    if d==3:print(g.rules,A,p,P)
if __name__=='__main__':
    for d in [3,4,6,9,12,18,24,30]:
        test(d,max(4,2*d//3+4)if d>3 else 4)
