from itertools import product,combinations
from math import comb
import random

def shift(old,d,i,new):
    out=old[:d]+old[d+1:]
    return out[:i]+(new,)+out[i:]

def table(x,y):
    rows=[[1]+[0]*len(y)]
    for token in x:
        p=rows[-1]
        rows.append([1]+[p[j+1]+(v==token)*p[j] for j,v in enumerate(y)])
    return rows

def adj(x,y,a,b):
    l=table(x,y)
    r=table(x[::-1],y[::-1])
    return (l[-1][-1],sum(l[a][j]*r[len(x)-b-1][len(y)-j-2] for j in range(len(y)-1)
                          if x[a]==y[j] and x[b]==y[j+1]))

def check():
    total=bad=0
    for n in range(1,9):
        for x in product('ab',repeat=n):
            for d,i,v in product(range(n),range(n),'ab'):
                y=shift(x,d,i,v)
                total+=1
                assert (x==y)==all(x[j]==y[j] for j in range(min(d,i),max(d,i)+1))
                if x!=y and x[d]==y[d] and x[i]==y[i]:
                    bad+=1
                    assert abs(d-i)>=2
                    if bad==1: print('first',x,y,d,i)
    print('edits',total,'misses',bad)
    rng=random.Random(507)
    tests=steps=ambiguous=0
    for n in range(2,13):
        for _ in range(32):
            x=''.join(rng.choice('ab') for _ in range(n))
            y=''.join(c for c in x if rng.randrange(2))
            a,b=sorted(rng.sample(range(n),2))
            valid=hit=0
            for ids in combinations(range(n),len(y)):
                steps+=1
                if ''.join(x[j] for j in ids)==y:
                    valid+=1
                    hit+=(a,b) in zip(ids,ids[1:])
            assert (valid,hit)==adj(x,y,a,b)
            tests+=1
            ambiguous+=0<hit<valid
    print('alignments',tests,steps,ambiguous)
    assert steps<1_000_000 and total<100000
    assert adj('aaa','aa',0,2)==(3,1)
    result=adj('a'*128,'a'*64,60,65)
    assert result==(comb(128,64),comb(122,62))
    print('large',result)
    head=('package p\n','func f() {\n')
    anchor=head+('{\n','{\n','}\n','}\n','}\n')
    target=shift(anchor,2,4,'}\n')
    def ok(lines):
        depth=0
        for c in ''.join(lines):
            depth+=(c=='{')-(c=='}')
            if depth<0: return False
        return depth==0
    assert ok(anchor) and not ok(target)
    assert [j for j,(a,b) in enumerate(zip(anchor,target)) if a!=b]==[3]
    print('projection',anchor,target)
    assert [i for i,x in enumerate(''.join(anchor)) if x=='\n']==[i for i,x in enumerate(''.join(target)) if x=='\n']
if __name__=='__main__': check()
