"""Exhaust repeatable nearest-port sets, long fallbacks and both ID orders."""
from itertools import combinations_with_replacement,product
from forktoll_maxima_control import observe,verify,chain
from forkexit_minimum_control import nearest


def run(where,build=False):
    ids=[2,3,4]
    # Seven distinct tips with all nonempty nearest sets.
    tips=list(range(10,17))
    ext=[(t,x) for t in tips for r,x in enumerate(ids) if ((t-9)>>r)&1]
    ext+=[(10,20),(20,21),(21,22),(22,23),(23,4)]
    misses={t:4 not in nearest(ext,t,ids) for t in tips}
    count=moved=tight=repeat=0
    samples=[]
    for i,k in product([1,5],range(4)):
        g=[(v,i) for v in ids]+ext
        alt=g+chain(2,4,6,k)
        for n in range(2,6):
            for word in combinations_with_replacement(tips,n):
                a=observe(g,word)[1]
                b=observe(alt,word)[1]
                count+=1
                if a!=b:
                    moved+=1
                    threshold=sum(misses[x] for x in word)+k+(i<4)
                    assert b[1]==4 and n>=threshold
                    if n==threshold:
                        tight+=1
                        if len(set(word))<n:
                            repeat+=1
                            if len(samples)<3:
                                samples.append((alt,list(word)))
    assert tight and repeat
    verify(where,samples)
    print(count,"comparisons",moved,"changes",tight,"tight",repeat,"tight with repetition")
