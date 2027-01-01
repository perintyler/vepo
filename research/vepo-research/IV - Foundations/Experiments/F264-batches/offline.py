from itertools import product, permutations
from math import comb,factorial
from batches import discover,plan

def compositions(n):
    for mask in range(1<<(n-1)):
        cut=[0]+[i for i in range(1,n) if (mask>>(i-1))&1]+[n]
        yield tuple(j-i for i,j in zip(cut,cut[1:]))
def counts(n,audit):
    for depths in compositions(n):
        h=n
        costs=[]
        for t in depths:
            if not audit and h==1:break
            if audit:
                layers=[k for k in range(1,2*h) if min(k,2*h-k)<=t]
            elif t==h:layers=list(range(1,2*h,2))
            else:layers=[k for k in range(1,2*h) if min(k,2*h-k)<=t and (k-t)%2==0]
            costs.append(sum(comb(h,k//2)*comb(h,k-k//2) for k in layers))
            h-=t
        yield tuple(costs)
def req(n,audit,r,width):
    try:return plan(n,r,audit=audit,width=width)
    except ValueError:return None
def calls(callback):
    for n,audit in product(range(1,9),(False,True)):
        a,b=tuple('abcdefgh'[:n]),tuple('ABCDEFGH'[:n])
        for r in range(1,n+1):
            steps=req(n,audit,r,15000)
            if steps is None:continue
            callback(a,b,r,steps,audit)

widths=(0,1,3,4,5,8,12,16,32,100,200,1000,15000)
plans=sum((n+1)*len(widths)*2 for n in range(1,9))
allcomps=sum(2**n for n in range(1,9))
total=plans+allcomps
def reserve(a,b,r,steps,audit):
    global total
    n=len(a)
    total+=(1+sum(s.work for s in steps))*(factorial(n)**2 if n<=4 else 1)
calls(reserve)
assert total<=600000
print('reserved',total,'plans',plans,'compositions',allcomps)
count=0
def tick(num=1):
    global count
    assert count+num<=total
    count+=num
for n,audit in product(range(1,9),(False,True)):
    options=list(counts(n,audit))
    tick(len(options))
    for r,w in product(range(n+1),widths):
        tick()
        best=min((sum(s) for s in options if len(s)<=r and max(s,default=0)<=w),default=15001)
        steps=req(n,audit,r,w)
        if best>15000:assert steps is None
        else:assert steps is not None and sum(s.work for s in steps)==best
cases=queries=0
def validate(a,b,r,steps,audit):
    global cases,queries
    n=len(a)
    if n==8:print('plan',audit,r,[s.work for s in steps])
    words=product(permutations(a),permutations(b)) if n<=4 else [(a[::-1],b[::-1])]
    for x,y in words:
        tick()
        cases+=1
        word=sum(zip(x,y),())
        def passes(w):
            i=w.index('|')
            before=set(w[:i])
            return all(not ({u,v}<=before) if u in a else bool({u,v}&before)
                       for u,v in zip(word,word[1:]))
        def check(orders):
            global queries
            tick(len(orders))
            queries+=len(orders)
            assert len(set(orders))==len(orders)
            return tuple(map(passes,orders))
        result=discover(a,b,'|',check,r,audit=audit)
        assert result.word==word and result.batches==steps
        order=list(a+('|',)+b)
        for i in result.route.swaps:
            order[i],order[i+1]=order[i+1],order[i]
            assert passes(order)
        assert tuple(order)==b+('|',)+a
calls(validate)
assert count==total
print('cases',cases,'queries',queries,'total',count)
