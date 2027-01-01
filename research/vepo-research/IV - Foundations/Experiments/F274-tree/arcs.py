import random
rng=random.Random(274)
w=8
cap=13**4+20*3000
assert cap<=100000
count=0
def check():
    global count
    count+=1
    assert count<=cap
def label(s):
    d=[0]*4
    result=[]
    for x in s:
        result.append((x,d[x]));d[x]+=1
    return result
P=label(list(range(4))*12)
byrank={x:i for i,x in enumerate(P)}
Q=label(([0,0,1,1,2,3]*4)+([0,1,2,2,3,3]*4))
pos={x:i for i,x in enumerate(Q)}
assert set(P)==set(Q)
E={(x,y) for i,x in enumerate(P) for y in P[i+1:i+1+w] if 0<pos[y]-pos[x]<=w}
compatible=0
for a in range(13):
    for b in range(13):
        for c in range(13):
            for d in range(13):
                check()
                t=[a,b,c,d]
                if all(t[x[0]]>x[1] or t[y[0]]<=y[1] for x,y in E):compatible+=1
assert compatible>=49
print('ideal',len(E),compatible)
# Larger planted offsets. Both words have bounded gaps. Check absence of all
# short common edges in the inner parts of the projected cross intervals.
for i in range(20):
    P=label(list(range(4))*2400)
    q=list(range(4));rng.shuffle(q)
    Q=label(([q[0],q[0],q[1],q[1],q[2],q[3]]*800)+([q[0],q[1],q[2],q[2],q[3],q[3]]*800))
    pos={x:j for j,x in enumerate(Q)}
    assert set(P)==set(Q)
    both=[[] for _ in range(len(P))]
    for j,x in enumerate(P):
        for k in range(max(j-w,0),min(j+w+1,len(P))):
            if abs(pos[x]-pos[P[k]])<=w:both[j].append(P[k][0])
    prefix=[(0,0,0,0)]
    for z,_ in Q:
        row=list(prefix[-1]);row[z]+=1;prefix.append(tuple(row))
    for _ in range(3000):
        check()
        t=rng.randint(3000,6600)
        a,b=rng.choice(q[:2]),rng.choice(q[2:])
        end=4*prefix[t][a]+a-4
        start=4*prefix[t][b]+b-4
        assert start+100<end
        u=rng.randrange(start-(end-start)//(16*w*w),end+(end-start)//(16*w*w)+1)
        if P[u][0]==a:assert b not in both[u]
        if P[u][0]==b:assert a not in both[u]
print('total',count,cap)
