import bisect,math,sys,random
from collections import Counter
print(sys.version)
total=0
def locate(keys,a,b,x,mode):
    calls=0
    lo=a
    hi=b
    if mode!='binary':
        step=1
        while lo<hi:
            j=min(hi-1,a+step-1)
            calls+=1
            if keys[j]>=x:
                hi=j
                break
            lo=j+1
            if mode=='both' and lo<hi:
                j=max(lo,b-step)
                calls+=1
                if keys[j]<x:
                    lo=j+1
                    break
                hi=j
            step*=2
    while lo<hi:
        j=(lo+hi)//2
        calls+=1
        if keys[j]<x:lo=j+1
        else:hi=j
    return lo,calls
def split(keys,l,r,x,V):
    global total
    total+=1
    assert total<=1000000
    p=bisect.bisect_left(keys,x,l,r)
    a=p-l;b=r-p;s=min(a,b)
    V['leftscan']+=a+(b>0)
    for m in ['binary','left','both']:
        y,c=locate(keys,l,r,x,m)
        assert y==p
        V[m]+=c
        if m=='both':assert c<=3*s.bit_length()+2,(a,b,c)
    V['log']+=s.bit_length()
    V['q']+=1
    return p
V=Counter()
for n in range(256):
    for rep in [1,3]:
        A=[i//rep for i in range(n)]
        for p in range(-1,n//rep+3):
            split(A,0,n,p,V)
print('local',V)
# Cross-multiplied potential inequality, binary gaps and extreme scales.
for t in [1,2,3,16,127,1024]:
    for a in range(129):
        for b in range(a,129):
            assert 2*(t+a)*(t+b)>=(t+a)*(t+a+b)
rng=random.Random(240)
print('shape k q binary left both leftscan log charge')
for k in [1,17,256,2048,16384]:
    A=list(range(k))
    for q in sorted({1,17,min(k,1024),k,2*k}):
        for name in ['left','right','median','irregular','dormant','alternating']:
            todo=[(0,k)]
            V=Counter()
            while V['q']<q and todo:
                l,r=todo.pop()
                if l==r:continue
                n=r-l
                if name=='left':x=l+1
                elif name=='right':x=r-1
                elif name=='median':x=l+(n+1)//2
                elif name=='alternating':x=l+1 if V['q']%2 else r-1
                else:x=rng.randrange(l,r+1)
                p=split(A,l,r,x,V)
                if name=='right':todo.append((l,p))
                elif name=='left':todo.append((p,r))
                elif name=='alternating':todo.append(max([(l,p),(p,r)],key=lambda s:s[1]-s[0]))
                elif n>1:
                    todo.append((p,r))
                    if name!='dormant' or rng.random()<.7:todo.append((l,p))
            m=V['q']
            charge=sum(min(m,k//(1<<j)) for j in range(k.bit_length()))
            assert V['log']<=charge
            print(name,k,m,*(V[a] for a in ['binary','left','both','leftscan','log']),charge)
print('total',total)

