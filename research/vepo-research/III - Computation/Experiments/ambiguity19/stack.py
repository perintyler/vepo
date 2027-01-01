from index import *
def observer(x):
    stack=[]
    actions=[]
    header=True
    for c in x:
        if header:
            assert c in (0,1,2)
            actions.append(('read',c))
            if c==2:header=False
            else:stack.append(c)
        else:
            assert c in (0,1)
            test=stack.pop()
            actions.append(('pop',test and c))
    assert not header and not stack
    return actions
def encode(m,s):
    return [int(x==1) for x in reversed(m)]+[2]+list(s)
trials=changes=0
# Every length-four self-accepting binary mask/source pair, every target.
for items in product([(0,1),(0,3),(1,2),(1,3)],repeat=4):
    s,m=map(list,zip(*items))
    if 2 in m:continue
    a=encode(m,s)
    expected=observer(a)
    for y in product([0,1],repeat=4):
        z=encode(m,y)
        assert (observer(z)==expected)==all(u>>c&1 for c,u in zip(y,m))
        trials+=1
    for i in range(4):
        z=a.copy()
        z[i]^=1
        assert observer(z)!=expected
        changes+=1
print('header unchanged',trials,'changed',changes)
# The periodic class can be compared as one bit per letter.
n=4096
s=[i%2 for i in range(n)]
m=[1<<x for x in s]
bits=sum(x<<i for i,x in enumerate(s))
for tag,offsets in [('repeated',[2]*64),('distinct',list(range(1,65)))]:
    w=Counter()
    index=compile_index(s,m,250000,w)
    full=words=merged=0
    seen=set()
    for d in offsets:
        length=n-d
        full+=length
        if d not in seen:
            merged+=length if d%2==0 else 1
            seen.add(d)
        ok=query(s,m,index,0,d,length,w)
        actual=True
        for i in range(0,length,64):
            words+=1
            if (bits^(bits>>d)) & (((1<<min(64,length-i))-1)<<i):
                actual=False
                break
        assert actual==ok==(d%2==0)
    print(tag,'requested',full,'sweep',merged,'word_checks',words,dict(w))
