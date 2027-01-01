from collections import defaultdict
from order_blocks import Work
def exclude(R,H,w):
    width=1<<len(H)
    mask=(1<<width)-1
    facts=defaultdict(int)
    for j,x in enumerate(H):
        # bit i denotes assignment with mismatch mask i
        step=1<<j
        a=mask//((1<<step)+1)
        facts[x]=a
        facts[-x]=mask^a
    bad=0
    while True:
        w.charge('passes',1,300)
        changed=False
        for c in R:
            w.charge('literals',len(c))
            prefix=[mask]
            for x in c:prefix.append(prefix[-1]&facts[-x])
            bad|=prefix[-1]
            suffix=mask
            for i in reversed(range(len(c))):
                x=c[i]
                forced=prefix[i]&suffix&~bad
                if forced&~facts[x]:
                    changed=True
                    facts[x]|=forced
                    bad|=facts[x]&facts[-x]
                suffix&=facts[-x]
        if not changed:break
    return [m for m in range(width)if not bad>>m&1]
