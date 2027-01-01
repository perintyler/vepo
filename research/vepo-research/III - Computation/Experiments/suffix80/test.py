from pathlib import Path
from collections import deque
code=(Path(__file__).parent.parent/'pulse79/test.py').read_text()
exec(code[:code.index('from pathlib import Path')])
def suffix_values(d):
    s=[0]
    for x in reversed(d):s.append(2*s[-1]+x)
    return list(reversed(s))
def sign_refs(s):
    return [classify(x) for x in s]
all_moves=0
def verify(L):
    global all_moves
    bound=1<<L
    queue=deque()
    for x in range(1-bound,bound):
        start=tuple((1 if x>=0 else -1)*((abs(x)>>i)&1) for i in range(L))
        queue.append((0,start))
    seen=set(queue)
    count=wrap=0
    stats=Counter()
    while queue:
        t,d=queue.popleft()
        old=suffix_values(d)
        assert all(abs(v)<1<<(L-i) for i,v in enumerate(old))
        assert abs(d[0])<=1 and all(abs(v)<=2 for v in d)
        for change in range(-2,3):
            x=old[0]+change
            if abs(x)>=bound:continue
            count+=1;all_moves+=1
            assert all_moves<=500000
            next_t=(t+1)%bound
            wrap+=next_t==0
            vec=list(d)
            vec[0]+=change
            for i in range(L):
                if next_t%(1<<i):break
                assert abs(vec[i])<=3
                k=(abs(vec[i])//2)*(-1 if vec[i]<0 else 1)
                vec[i]-=2*k
                if i+1<L:vec[i+1]+=k
                else:assert k==0
            ss=suffix_values(vec)
            assert ss[0]==x
            # Inject every reachable pre-state into the actual word kernel.
            p=Pulse.__new__(Pulse)
            p.clock=t;p.L=L;p.stats=stats
            p.d=[classify(v) for v in d]
            p.h=sign_refs(old)
            assert p.update(classify(change))==U*int(x>=0)
            assert p.clock==next_t and p.d==[classify(v) for v in vec] and p.h==sign_refs(ss)
            new=(next_t,tuple(vec))
            if new not in seen:seen.add(new);queue.append(new)
    print(L,len(seen),count,wrap,dict(stats))
    if L==2:assert (1,(-1,2)) not in seen
for L in range(1,6):verify(L)
p=Pulse.__new__(Pulse)
p.clock=1;p.L=2;p.stats=Counter()
p.d=[classify(-1),classify(2)]
p.h=sign_refs([3,2,0])
try:p.update(classify(0))
except AssertionError:print('noncanonical rejected',all_moves)
else:raise AssertionError

