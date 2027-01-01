from itertools import combinations,product
from broadcast import Broadcast,compact,longest,split
from collections import defaultdict
merges=tries=found=0
orders=partitions=hits=0
for n in range(1,6):
    arcs=list(combinations(range(n),2))
    for m in range(1<<len(arcs)):
        d=[1<<i for i in range(n)]
        for t,(i,j) in enumerate(arcs):
            if m>>t&1:d[j]|=d[i]
        g=[sum(1<<j for j in range(n) if not (d[i]>>j|d[j]>>i)&1) for i in range(n)]
        ideals=[x for x in range(1<<n) if all(not x>>j&1 or not d[j]&~x for j in range(n))]
        from chunks import Recognizer,plan,summary
        from cutrank import signatures
        f=(1<<n)-1
        for s in range(1<<n):
            by_mask={}
            by_completions={}
            x=s
            while True:
                key=summary(d,s,x)
                ext=tuple(y&~s for y in ideals if y&s==x)
                assert by_mask.setdefault(key,ext)==ext
                assert by_completions.setdefault(ext,key)==key
                assert (key is None)==(not ext)
                tries+=1
                if x==0:break
                x=(x-1)&s
            if s:
                i=(s&-s).bit_length()-1
                j=s.bit_length()
                if s==((1<<j)-(1<<i)):
                    assert len(by_mask)-(None in by_mask)<=len(signatures(d,(1<<i)-1)[0])*len(signatures(d,(1<<j)-1)[0])
        for seq in (list(range(n)),list(range(0,n,2))+list(range(1,n,2))):
            z=Recognizer(d,plan(seq))
            for s in range(f+1):
                assert z.accepts(s)==(s in ideals)
                found+=1
        orders+=1
print(orders,tries,found)
