"""Latent profiles for early masks and later menu choices."""
from itertools import combinations_with_replacement as multisets, accumulate
from math import prod,comb
from fractions import Fraction as F
from collections import Counter
from functools import cache
from pathlib import Path
import json,sys
if not __debug__: raise RuntimeError
c=Counter(json.loads(Path("prior.json").read_text())) if Path("prior.json").exists() else Counter(reserve=5000)
def tick(key,n=1):
    if c.total()+n>190000: raise RuntimeError("aggregate")
    c[key]+=n

def profiles(n):
    return list(multisets(range(1,5),n))

@cache
def exact(p):
    tick("early")
    d=[0]*16
    d[15]=1
    for k in p:
        e=[0]*16
        for m in range(16):
            for i in range(k):
                e[m&~(1<<i)]+=d[m]*(12//k)
        d=e
    assert sum(d)==12**len(p)
    return tuple(d)

def bysize(d):
    return [tuple(sorted((v for m,v in enumerate(d) if m.bit_count()==j),reverse=True)) for j in range(5)]

@cache
def completion(p):
    tick("late")
    d=exact(p)
    return tuple(sum(d[j] for j in range(16) if m&j==0) for m in range(16))

def relaxed(a):
    b=8-a
    late=[bysize(completion(p)) for p in profiles(b)]
    # For any t masks of the same size, split their assignments between the codewords.
    envelope=[]
    for j in range(5):
        top=[max(sum(v[j][:k]) for v in late) for k in range(comb(4,j)+1)]
        envelope.append([max(top[i]+top[k-i] for i in range(k+1)) for k in range(1,len(top))])
    scores=[]
    for p in profiles(a):
        tick("relax")
        score=0
        for row,bounds in zip(bysize(exact(p)),envelope):
            score+=sum((x-y)*v for x,y,v in zip(row,row[1:]+(0,),bounds))
        scores.append((F(score,12**8),p))
    bad=sorted(((round(float(f),5),p) for f,p in scores if f>F(602,729)),reverse=True)
    print(a,"bad",len(bad),bad[:5],"best",max(scores))
    return envelope
def finish():
    print(c,c.total())
    with open(sys.argv[1],"x") as f: json.dump(c,f)

if __name__=="__main__":
    for a in range(2,8):
        relaxed(a)
    finish()

