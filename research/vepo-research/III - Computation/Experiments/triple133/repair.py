from collections import Counter
import sys
print(sys.version)
ct=Counter()
def pair(a,b):
    return sum(a+b)+1-max(min(a[0],b[0]),min(a[1],b[1]))
for h in range(1,201):
    # First y, then only y until death or first x
    for y in range(1,h+1):
        assert y+1+pair((h-1,2*h),(2*h,h-y))>=5*h+2
        ct['mixed']+=1
    assert h+1+pair((h,2*h),(h,h))>=5*h+2
    # First x, then x until A's first capacity is zero or y occurs
    for x in range(1,h):
        assert x+1+pair((h-x,2*h),(2*h,h-1))>=5*h+2
        ct['mixed']+=1
    for s in range(2*h+1):
        # h x outcomes. Then s debits on B only. Then one y on A,C.
        # Next x kills A or next y makes the A,B pair sufficient.
        a,b,c=(0,2*h-1),(2*h-s,h),(h-1,h-1)
        assert h+s+2+pair(b,c)>=5*h+2
        assert h+s+2+pair(a,(b[0],h-1))>=5*h+2
        ct['switch']+=2
    # No y before B dies
    assert h+2*h+1+pair((0,2*h),(h-1,h))>=5*h+2
    ct['terminal']+=2
print(ct)
