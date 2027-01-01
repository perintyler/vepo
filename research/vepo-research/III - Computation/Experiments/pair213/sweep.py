import sys,itertools,math,random
from fractions import Fraction as F
print(sys.version)
cases=steps=0
def simulate(labels,S,order,sweep,cut):
    global cases,steps
    cases+=1
    assert cases<=1000000
    # abstract disclosure supersets with self always known.
    # 0 in A. Process uniform permutation until first B if not disclosed.
    A,B=S
    n=len(order);full=(1<<n)-1
    paid=learned=0
    def close(i):
        nonlocal learned
        global steps
        bit=1<<i
        if learned&bit:return
        todo=bit
        while todo:
            steps+=1
            assert steps<=2000000
            b=todo&-todo
            learned|=b
            j=b.bit_length()-1
            todo=(todo|S[labels[j]][j])&~learned
    for z,i in enumerate(order):
        if not sweep:break
        paid+=1
        close(i)
        if labels[i]:break
    if sweep:
        budget=math.ceil(n/cut)+cut
        for j in range(n):
            if not budget:break
            if (A[j]&~learned).bit_count()>cut and not learned>>j&1:
                budget-=1
                paid+=1
                close(j)
    for i in order:
        if not learned>>i&1:
            paid+=1
            close(i)
    assert learned==full
    return paid
rng=random.Random(213)
for n in range(3,8):
    orders=list(itertools.permutations(range(n)))
    largest=0
    for _ in range(14):
        labels=[0]+[rng.randrange(2) for i in range(n-2)]+[1]
        S=[[1<<i for i in range(n)] for a in range(2)]
        u,v=0,n-1
        for i in range(n):
            if rng.randrange(2):S[0][u]|=1<<i
            else:S[1][v]|=1<<i
            # make alternative, unobserved signatures disagree
            S[1-labels[i]][i]|=rng.randrange(1<<n)
        mean=F(sum(simulate(labels,S,o,False,0) for o in orders),len(orders))
        largest=max(largest,mean)
        assert mean<=F(n+2,2)
        alt=F(sum(simulate(labels,S,o,True,1) for o in orders),len(orders))
        assert alt<=n
    print('n known worst upper',n,largest,F(n+2,2))
for n in (32,128,512):
    for count in (1,2,math.ceil(n**.5),n//2):
        labels=[0]*(n-count)+[1]*count
        S=[[1<<i for i in range(n)] for _ in range(2)]
        S[0][0]|=(1<<(n//2))-1
        S[1][-1]|=((1<<n)-1)^((1<<(n//2))-1)
        for i in range(n-count,n):S[0][i]=(1<<n)-1
        costs=[]
        for _ in range(100):
            order=list(range(n));rng.shuffle(order)
            costs.append(simulate(labels,S,order,True,math.ceil(n**(2/3))))
        print('sample n minority mean',n,count,sum(costs)/len(costs))
print('cases steps',cases,steps)
