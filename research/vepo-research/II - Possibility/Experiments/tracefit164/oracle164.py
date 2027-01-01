from fit164 import *
from random import Random
def count(cubes,m):return sum(not a&~m and not b&m for a,b in cubes)
def oracle():
    rng=Random(16401)
    tried=legal=0
    for i in range(180):
        n=i%9+1
        rules=[(-j,k) for j in range(1,n+1) for k in range(1,n+1) if k!=j and rng.randrange(10)==0]
        cubes=[]
        for j in range(10):
            m=rng.randrange(1<<n)
            s=rng.randrange(1<<n)
            cubes.append((m&s,m&~s))
        G=Groups(list(range(n)),rules)
        _,rewards=normalize(G,cubes)
        val,x,m=mwis(rewards,Work())
        z=sum(G.units[i.bit_length()-1] for i in bits(x))
        assert count(cubes,z)==val
        best=0
        for mask in range(1<<n):
            tried+=1
            if all(not mask>>(abs(a)-1)&1 or mask>>(b-1)&1 for a,b in rules):
                legal+=1
                best=max(best,count(cubes,mask))
        assert val==best
    print('tiny',tried,legal)
def read():
    for line in (E/'first.log').read_text().splitlines():
        if line.startswith('graph'):
            _,tag,j=line.split()
            paths,rules,cubes,gains,base=json.loads(j)
            G=Groups(paths,rules)
            yield tag,G,cubes,gains,base
def greedy(G,rewards):
    a=b=0
    for (x,y),v in rewards.most_common():
        if not (a&y or b&x):a|=x;b|=y
    return sum(v for (u,w),v in rewards.items() if not(u&~a or w&a))
if __name__=='__main__':
    oracle()
    for tag,G,cubes,gains,base in read():
        counts,rewards=normalize(G,cubes)
        print(tag,'greedy',greedy(G,rewards),'constant',rewards[0,0],'matching both signs',sum(v for (a,b),v in rewards.items() if a and b),'maxwidth',max((a|b).bit_count() for a,b in rewards))
